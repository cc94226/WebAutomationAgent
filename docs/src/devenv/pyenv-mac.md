## Introduction

[`pyenv`](https://github.com/pyenv/pyenv) lets you easily switch between multiple versions of Python. It's
simple, unobtrusive, and follows the UNIX tradition of single-purpose
tools that do one thing well.

### What `pyenv` _does..._

* Lets you **change the global Python version** on a per-user basis.
* Provides support for **per-project Python versions**.
* Allows you to **override the Python version** with an environment variable.
* Searches for commands from **multiple versions of Python at a time**.
  This may be helpful to test across Python versions with [tox](https://pypi.python.org/pypi/tox).

### In contrast with `pythonbrew` and `pythonz`, `pyenv` _does not..._

* **Depend on Python itself.** `pyenv` was made from pure shell scripts.
    There is no bootstrap problem of Python.
* **Need to be loaded into your shell.** Instead, `pyenv'`s shim
    approach works by adding a directory to your `PATH`.
* **Manage virtualenv.** Of course, you can create [virtualenv](https://pypi.python.org/pypi/virtualenv)
    yourself, or [pyenv-virtualenv](https://github.com/pyenv/pyenv-virtualenv)
    to automate the process.

## Installation

1. Install with [Homebrew](https://brew.sh):

     ```bash
     brew update
     brew upgrade
     brew install pyenv
     ```

2. Set up your shell environment for `pyenv`
     - for `zsh`:

         Append bellow instructions to `~/.zshrc`:

         ```bash
         export PYENV_ROOT="$HOME/.pyenv"
         [[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"
         eval "$(pyenv init -)"
         ```

     - for `bash`:

         Append bellow instructions to `~/.bashrc`:

         ```bash
         export PYENV_ROOT="$HOME/.pyenv"
         command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"
         eval "$(pyenv init -)"
         ```

3. OPTIONAL. To fix `brew doctor`'s warning *""config" scripts exist outside your system or Homebrew directories"*

     If you're going to build Homebrew formulae from source that link against Python like Tkinter or NumPy (This is only generally the case if you are a developer of such a formula, or if you have an EOL version of MacOS for which prebuilt bottles are no longer provided and you are using such a formula).

     To avoid them accidentally linking against a Pyenv-provided Python, add the following line into your interactive shell's configuration:

     - for `zsh`:

         Append bellow instructions to `~/.zshrc`:

         ```bash
         alias brew='env PATH="${PATH//$(pyenv root)\/shims:/}" brew'
         ```

     - for `bash`:

         Append bellow instructions to `~/.bashrc`:

         ```bash
         alias brew='env PATH="${PATH//$(pyenv root)\/shims:/}" brew'
         ```

4. Restart your shell

     For the `PATH` changes to take effect.

     ```bash
     exec "$SHELL"
     ```

5. Install [`pyenv-update`](https://github.com/pyenv/pyenv-update)

     Installing `pyenv-update` as a pyenv plugin will give you access to the pyenv update command.

     ```bash
     git clone https://github.com/pyenv/pyenv-update.git $(pyenv root)/plugins/pyenv-update
     ```

## Uninstalling

The simplicity of `pyenv` makes it easy to temporarily disable it, or uninstall from the system.

1. To disable `pyenv` managing your Python versions, simply remove the `pyenv init` invocations from your shell startup configuration. This will remove `pyenv` shims directory from `PATH`, and future invocations like python will execute the system Python version, as it was before `pyenv`.

     `pyenv` will still be accessible on the command line, but your Python apps won't be affected by version switching.

2. To completely uninstall `pyenv`, remove all Pyenv configuration lines from your shell startup configuration, and then remove its root directory. This will delete all Python versions that were installed under the `$(pyenv root)/versions/` directory:

     ```bash
     rm -rf $(pyenv root)
     brew uninstall pyenv
     ```

## Usage

### Update `pyenv` and plugins

To update `pyenv` and plugins (including `pyenv-update`), execute bellow command

```bash
pyenv update
```

### List all installed Python versions

Lists all Python versions found in `$(pyenv root)/versions/*'.

```bash
pyenv versions
```

If you want to whether a specific version (e.g. 3.12.7) is installed, you can use `pyenv versions`:

```bash
pyenv versions | grep 3.12.7
```

### Install additional Python versions

To install additional Python versions, use `pyenv install`.

For example, to download and install Python 3.12.7, run:

```bash
pyenv install 3.12.7
```

Running `pyenv install -l` gives the list of all available versions.

!!! info

    Most Pyenv-provided Python releases are source releases and are built
    from source as part of installation (that's why you need Python build dependencies preinstalled).
    You can pass options to Python's `configure` and compiler flags to customize the build,
    see [_Special environment variables_ in Python-Build's](https://github.com/pyenv/pyenv/blob/master/plugins/python-build/README.md#special-environment-variables)
    for details.

!!! info

    If you are having trouble installing a Python version,
    please visit the wiki page about
    [Common Build Problems](https://github.com/pyenv/pyenv/wiki/Common-build-problems).

!!! tip

    If you'd like a faster interpreter at the cost of longer build times,
    see [_Building for maximum performance_ in Python-Build's](https://github.com/pyenv/pyenv/blob/master/plugins/python-build/README.md#building-for-maximum-performance).

### Switch between Python versions

To select a Pyenv-installed Python as the version to use, run one
of the following commands:

- `pyenv shell <version>` -- select just for current shell session
- `pyenv local <version>` -- automatically select whenever you are in the current directory (or its subdirectories)
- `pyenv global <version>` -- select globally for your user account

E.g., to select the above-mentioned newly installed Python 3.10.4 as your preferred version to use:

```bash
pyenv global 3.10.4
```

Now whenever you invoke `python`, `pip` etc., an executable from the Pyenv-provided
3.10.4 installation will be run instead of the system Python.

Using "`system`" as a version name would reset the selection to your system-provided Python.

### Uninstall Python versions

As time goes on, you will accumulate Python versions in your
`$(pyenv root)/versions` directory.

To remove old Python versions, use `pyenv uninstall <versions>`
