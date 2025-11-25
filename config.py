import configparser
import os

class Config:
    def __init__(self, config_file='config.ini'):
        self.config = configparser.ConfigParser()
        self.config_file = config_file
        self.load()

    def load(self):
        """Loads configuration from the INI file."""
        if not os.path.exists(self.config_file):
            # If config file doesn't exist, we could raise an error or create a default one.
            # For now, we'll just print a warning and rely on defaults if we had them,
            # but here we expect the file to exist as per Step 3 plan.
            print(f"WARNING: Configuration file {self.config_file} not found.")
            return

        self.config.read(self.config_file)

    def get(self, section, key, fallback=None):
        """Retrieves a configuration value."""
        return self.config.get(section, key, fallback=fallback)

    def get_int(self, section, key, fallback=None):
        """Retrieves a configuration value as an integer."""
        return self.config.getint(section, key, fallback=fallback)

    def get_boolean(self, section, key, fallback=None):
        """Retrieves a configuration value as a boolean."""
        return self.config.getboolean(section, key, fallback=fallback)

# Global settings instance
# We assume config.ini is in the project root, which is one level up from ddss/
# However, since we run from project root, 'config.ini' relative path should work.
settings = Config(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config.ini'))
