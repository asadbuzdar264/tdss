"""
Observability & Metrics - Step 102
SLO monitoring, metrics collection, and alerting.
"""

import time
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


@dataclass
class Metric:
    """Single metric data point"""
    name: str
    value: float
    timestamp: float = field(default_factory=time.time)
    tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class SLO:
    """Service Level Objective"""
    name: str
    metric_name: str
    threshold: float
    comparison: str  # 'lt', 'gt', 'eq'
    window_seconds: int = 300  # 5 minutes
    
    def check(self, value: float) -> bool:
        """Check if value meets SLO"""
        if self.comparison == 'lt':
            return value < self.threshold
        elif self.comparison == 'gt':
            return value > self.threshold
        elif self.comparison == 'eq':
            return abs(value - self.threshold) < 0.001
        return False


class MetricsCollector:
    """
    Metrics collection and monitoring system.
    Tracks latency, error rates, P&L drift, and system health.
    """
    
    def __init__(self, retention_seconds: int = 3600):
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.retention_seconds = retention_seconds
        self.slos: Dict[str, SLO] = {}
        self.slo_violations: List[Dict[str, Any]] = []
        logger.info("MetricsCollector initialized")
    
    def record(self, name: str, value: float, tags: Optional[Dict[str, str]] = None):
        """Record a metric"""
        metric = Metric(name=name, value=value, tags=tags or {})
        self.metrics[name].append(metric)
        
        # Check SLOs
        self._check_slos(name, value)
    
    def record_latency(self, operation: str, latency_ms: float):
        """Record operation latency"""
        self.record(f"latency.{operation}", latency_ms, {'unit': 'ms'})
    
    def record_error(self, error_type: str):
        """Record an error occurrence"""
        self.record(f"error.{error_type}", 1.0, {'type': error_type})
    
    def record_pnl_drift(self, expected: float, actual: float):
        """Record P&L drift"""
        drift = abs(actual - expected)
        drift_pct = (drift / abs(expected)) * 100 if expected != 0 else 0
        self.record("pnl.drift", drift_pct, {'unit': 'percent'})
    
    def record_system_health(self, cpu: float, memory: float, disk: float):
        """Record system health metrics"""
        self.record("system.cpu", cpu, {'unit': 'percent'})
        self.record("system.memory", memory, {'unit': 'percent'})
        self.record("system.disk", disk, {'unit': 'percent'})
    
    def add_slo(self, slo: SLO):
        """Add an SLO to monitor"""
        self.slos[slo.name] = slo
        logger.info(f"SLO added: {slo.name}")
    
    def _check_slos(self, metric_name: str, value: float):
        """Check if metric violates any SLOs"""
        for slo_name, slo in self.slos.items():
            if slo.metric_name == metric_name:
                if not slo.check(value):
                    violation = {
                        'slo_name': slo_name,
                        'metric_name': metric_name,
                        'value': value,
                        'threshold': slo.threshold,
                        'timestamp': datetime.now().isoformat()
                    }
                    self.slo_violations.append(violation)
                    logger.warning(f"SLO violation: {slo_name} - {metric_name}={value} (threshold: {slo.threshold})")
    
    def get_metric(self, name: str, window_seconds: Optional[int] = None) -> List[Metric]:
        """Get metrics for a specific name"""
        if name not in self.metrics:
            return []
        
        metrics = list(self.metrics[name])
        
        if window_seconds:
            cutoff = time.time() - window_seconds
            metrics = [m for m in metrics if m.timestamp >= cutoff]
        
        return metrics
    
    def get_average(self, name: str, window_seconds: int = 300) -> Optional[float]:
        """Get average value for a metric"""
        metrics = self.get_metric(name, window_seconds)
        if not metrics:
            return None
        return sum(m.value for m in metrics) / len(metrics)
    
    def get_percentile(self, name: str, percentile: float, window_seconds: int = 300) -> Optional[float]:
        """Get percentile value for a metric"""
        metrics = self.get_metric(name, window_seconds)
        if not metrics:
            return None
        
        values = sorted([m.value for m in metrics])
        index = int(len(values) * (percentile / 100))
        return values[min(index, len(values) - 1)]
    
    def get_error_rate(self, error_type: str, window_seconds: int = 300) -> float:
        """Get error rate (errors per second)"""
        metrics = self.get_metric(f"error.{error_type}", window_seconds)
        if not metrics:
            return 0.0
        return len(metrics) / window_seconds
    
    def get_slo_violations(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent SLO violations"""
        return self.slo_violations[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        return {
            'total_metrics': sum(len(m) for m in self.metrics.values()),
            'metric_types': len(self.metrics),
            'slos_configured': len(self.slos),
            'slo_violations': len(self.slo_violations),
            'metric_names': list(self.metrics.keys())
        }


class AlertManager:
    """
    Alert management system.
    Triggers alerts based on metrics and SLO violations.
    """
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics = metrics_collector
        self.alert_handlers = []
        logger.info("AlertManager initialized")
    
    def add_handler(self, handler):
        """Add an alert handler (callable)"""
        self.alert_handlers.append(handler)
    
    def trigger_alert(self, alert_type: str, message: str, severity: str = "warning"):
        """Trigger an alert"""
        alert = {
            'type': alert_type,
            'message': message,
            'severity': severity,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.warning(f"Alert triggered: {alert_type} - {message}")
        
        # Call handlers
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                logger.error(f"Alert handler failed: {e}")
    
    def check_latency_slo(self, operation: str, threshold_ms: float):
        """Check if latency exceeds threshold"""
        avg_latency = self.metrics.get_average(f"latency.{operation}", 300)
        if avg_latency and avg_latency > threshold_ms:
            self.trigger_alert(
                "latency_slo_violation",
                f"{operation} latency {avg_latency:.2f}ms exceeds {threshold_ms}ms",
                "warning"
            )
    
    def check_error_rate(self, error_type: str, threshold_per_sec: float):
        """Check if error rate exceeds threshold"""
        error_rate = self.metrics.get_error_rate(error_type, 300)
        if error_rate > threshold_per_sec:
            self.trigger_alert(
                "error_rate_high",
                f"{error_type} error rate {error_rate:.2f}/s exceeds {threshold_per_sec}/s",
                "critical"
            )


# Global instances
_metrics_collector = None
_alert_manager = None


def get_metrics_collector() -> MetricsCollector:
    """Get global metrics collector instance"""
    global _metrics_collector
    if _metrics_collector is None:
        _metrics_collector = MetricsCollector()
        
        # Add default SLOs
        _metrics_collector.add_slo(SLO(
            name="order_placement_latency",
            metric_name="latency.order_placement",
            threshold=100.0,  # 100ms
            comparison="lt"
        ))
        _metrics_collector.add_slo(SLO(
            name="signal_generation_latency",
            metric_name="latency.signal_generation",
            threshold=50.0,  # 50ms
            comparison="lt"
        ))
    return _metrics_collector


def get_alert_manager() -> AlertManager:
    """Get global alert manager instance"""
    global _alert_manager
    if _alert_manager is None:
        _alert_manager = AlertManager(get_metrics_collector())
    return _alert_manager
