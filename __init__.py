import os
import toml
import dotenv
from typing import Any


class RConfig:
    OBJECT = 'object'
    ENV = 'env'
    FILE = 'file'
    _POLICY = [OBJECT, ENV, FILE]

    def __init__(self, config_file: str | None = None, obj: object | None = None, policy: list = None):
        """
        Helps you manage loading and getting configuration values for your software,
        it can load from TOML file, read from object attributes, or from environment variables.
        You can specify the priority policy, like `policy = [ENV, FILE]`.
        null values are also supported, meaning you can set an object attribute to None, and it will be considered a valid value and returned.
        :param config_file: Optional, specify a toml file.
        :param obj: Optional, specify any Python object with attributes.
        :param policy: Optional, specify priority policy, use class constants `OBJECT, ENV, FILE`.
        """
        self._config = toml.load(config_file) if config_file else None
        self._obj = obj
        self.policy = policy if policy else self._POLICY

    @staticmethod
    def load_dotenv(dotenv_path: str | None = None):
        """
        Wrapper to load .env file.
        :param dotenv_path: keep None to use .env in the current working directory.
        :return: None
        """
        dotenv.load_dotenv(dotenv_path)

    @property
    def policy(self):
        """
        Get the sequence of priorities.
        :return: list.
        """
        return self._policy

    @policy.setter
    def policy(self, value: list):
        """
        Set the sequence of policies, this method checks for issues in the sequence and raises errors.
        :param value: list of numbers, use class constants `OBJECT, ENV, FILE`.
        :return: None.
        """
        if len(value) > 3:
            raise ValueError("Policy Sequence must be of length 3 or less.")
        if len(value) <= 0:
            raise ValueError("Policy Sequence can't be empty. no point in doing that")
        if len(value) != len(set(value)):
            raise Warning("Your Policy Sequence contains duplicate values! which makes no sense.")
        self._policy = value

    def _get_from_object(self, name: str) -> tuple[Any, bool]:
        """
        load value from object attribute.
        :param name: attribute name, Case sensitive.
        :return: tuple of two values, the actual value at 0 or None, boolean at 1 specifying if the value exists or not.
        """
        if self._obj is None:  # when no object is existed, return None
            return None, False
        if not hasattr(self._obj, name):  # if the object doesn't have the attribute, return None
            return None, False
        value = getattr(self._obj, name)  # read the attribute
        return value, True  # Return even if the value is None

    def _get_from_file(self, name: str) -> tuple[Any, bool]:
        """
        load value from config file.
        :param name: key name, Case sensitive.
        :return: tuple of two values, the actual value at 0 or None, boolean at 1 specifying if the value exists or not.
        """
        if self._config is None:  # when no config is there, return None
            return None, False
        if name not in self._config:  # if the key is not in the config file, return None
            return None, False
        value = self._config.get(name)  # read the key
        return value, True

    @staticmethod
    def _get_from_env(name: str) -> tuple[Any, bool]:
        """
        load value from environment variables.
        :param name: key name, Case sensitive.
        :return: tuple of two values, the actual value at 0 or None, boolean at 1 specifying if the value exists or not.
        """
        if name not in os.environ:  # if not there return None
            return None, False
        value = os.environ.get(name)  # read value from environment variables
        return value, True

    def get(self, name: str, default=None):
        """
        Get specific value.
        :param name: key name, Case sensitive.
        :param default: set a default value.
        :return: Any.
        """
        current_buffer_value = current_buffer_state = None  # default values to avoid IDE warnings
        for policy in self._policy:  # loop the sequence of policy and act upon it
            match policy:  # check which policy is set first and only execute its corresponding method (one method will be executed in each loop)
                case self.OBJECT:
                    current_buffer_value, current_buffer_state = self._get_from_object(name)
                case self.ENV:
                    current_buffer_value, current_buffer_state = self._get_from_env(name)
                case self.FILE:
                    current_buffer_value, current_buffer_state = self._get_from_file(name)
                case _:  # when you have unsupported policy raise an error
                    raise ValueError(f'Policy "{policy}" is not supported.')
            if current_buffer_state:  # check if the value exists (even if its None)
                return current_buffer_value  # return it
        return default  # when the value was not found, return the default value

    def __getitem__(self, name: str):
        return self.get(name)

    def __repr__(self):
        return f'<{self.__class__.__name__}({self.policy})>'