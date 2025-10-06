import configparser
import os
import re
from pathlib import Path

class CustomConfigParser:
    def __init__(self, ini_path):
        self.configDict = {}
        self._parse_ini(ini_path)

    def _substitute(self, value, defaults):
        # Substitute ${VAR_NAME} with env or defaults
        pattern = re.compile(r'\${(.*?)}')
        def replacer(match):
            var = match.group(1)
            # Try environment variable first, then defaults, then None
            return os.environ.get(var.upper()) or defaults.get(var.lower()) or None

        # If the value itself is a variable, and it resolves to None, return None
        if pattern.fullmatch(value):
            return replacer(pattern.fullmatch(value))

        # Otherwise, substitute all occurrences in the string
        return pattern.sub(replacer, value)

    def _parse_ini(self, ini_path):
        parser = configparser.ConfigParser()
        parser.read(ini_path)
        # Get defaults from [default] section
        defaults = dict(parser.items('default')) if parser.has_section('default') else {}

        for section in parser.sections():
            self.configDict[section] = {}
            for key, value in parser.items(section):
                resolved = self._substitute(value, defaults)
                # Set environment variable only if resolved value is not None
                if resolved is not None:
                    env_key = key.upper()
                    os.environ[env_key] = str(resolved) # Ensure it's a string for os.environ
                self.configDict[section][key] = resolved

        # Also add defaults to configDict and env if not already set
        # This part needs to be adjusted to fit the new structure if defaults are to be explicitly stored
        # For now, defaults are only used for substitution, not stored directly in the nested configDict
        # unless they are explicitly defined in a section other than 'default'.
        # If a default value is meant to be a top-level env var, it should be handled here.
        for key, value in defaults.items():
            env_key = key.upper()
            # Only set as environment variable if not already set by a section
            if env_key not in os.environ:
                os.environ[env_key] = value

