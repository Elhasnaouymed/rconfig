# RConfig

Another Configuration parser, but this one is not bloater, it's flexible, and easy to use.

### **Features:**

- Reads configuration from multiple sources.
    - Python objects' attributes.
    - environment variables.
    - TOML file.
- Lets you choose where to read from and the order of reading _(aka priority policy)_.
- has a wrapper named `load_dotenv()` to load `.env` files quickly.
- Supports `None` values in Objects _(only)_, yes that's a feature not a bug!

## Example Scenario

Let's say you have a backend server that has to connect to a database, and has to have a secret key,
also needs to know where to save user images and sessions, you typically would have a `.env` file like this:

```dotenv
SECRET_KEY='4260c76a68376914159f8a62434b24d0f160c94932157f74a137d9440afd5a09'
DATABASE_URI='postgresql://myuser:supersecret@localhost:5432/mydatabase'
```

and a config file like this, `SEED` might be used to generate random numbers or something like that:

```toml
SEED = 100
IMAGES_DIR = 'images/'
SESSIONS_DIR = 'sessions/'
```

As you still in Development stage, you do not want to use the production DB, and also might be good idea to use different seed in this stage of development.

## Example Code

**RConfig** lets you load `.env` file as well as TOML config file to have access to all their values,
But we will also use a Python Class to set our Prioritized values like this:

```python
from rconfig import RConfig


class DevelopmentConfig:
    DATABASE_URI = 'sqlite:///:memory:'


config = RConfig('config.toml', DevelopmentConfig)
config.load_dotenv()
print(config.policy)  # prints the default policy

# > ['object', 'env', 'file']
```

As you see in the default policy _(`['object', 'env', 'file']`)_, our object values will be used first, so now we have shadowed the `.env`'s `DATABASE_URI` as long as we have `DevelopmentConfig` in
use.

This will be our code for testing, but don't run it just yet:

```python
print('SECRET_KEY :', config['SECRET_KEY'])
print('DATABASE_URI :', config['DATABASE_URI'])
print('SEED :', config['SEED'])
print('IMAGES_DIR :', config['IMAGES_DIR'])
print('SESSIONS_DIR :', config['SESSIONS_DIR'])
print()
print('NON_EXISTING :', config['NON_EXISTING'])
print('APP_NAME :', config.get('APP_NAME', 'Default App Name'))
```

Before we Run our code, we will pass `SEED=200` in our shell before our command to make it a SHELL environment variable and see what happens:

```shell
SEED=200 python main.py

# SECRET_KEY : 4260c76a68376914159f8a62434b24d0f160c94932157f74a137d9440afd5a09
# DATABASE_URI : sqlite:///:memory:
# SEED : 200
# IMAGES_DIR : images/
# SESSIONS_DIR : sessions/
# 
# NON_EXISTING : None
# APP_NAME : Default App Name
```

- We Notice that `DATABASE_URI` was used from our `DevelopmentConfig` object;
- `SEED` was used from the Shell Environment;
- The rest values was chosen from both `.env` and the TOML file;
- There is also a non-existing value which returned None;
- And another non-existing value but with _'Default App Name'_ as default, and it was also there;

**I hope that the previous example is clear.**

---

> **You can change the policy using `RConfig.policy` property, pass a list to it like this `[RConfig.ENV, RConfig.FILE]`.**

> **You don't have to use Objects and Config Files or even load `.env`, no error will happen.**

> **If you want to overwrite a value with None, use `Object.key=None`, as `RConfig` does support None values so it will be returned first.**