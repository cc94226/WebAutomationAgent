## Introduction

[`pyenv`](https://github.com/pyenv-win/pyenv-win) lets you easily switch between multiple versions of Python. It's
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

Currently, `pyenv` supports the following ways, choose any of your comfort:

- [PowerShell](#powershell) - easiest way
- [Git Commands](#git-commands) - default way + adding manual settings
- [Pyenv zip](#pyenv-zip) - manual installation
- [Chocolatey](#chocolatey)

Hurray! When you are done, here are steps to [Validate installation](#validate-installation)

!!! note

    If you are running Windows 10 1905 or newer, you might need to disable the built-in Python launcher via **Start** > **Manage App Execution Aliases** and turning off the **App Installer** aliases for Python.

### PowerShell

The easiest way to install pyenv-win is to run the following installation command in a PowerShell terminal:

```pwsh
Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/pyenv-win/pyenv-win/master/pyenv-win/install-pyenv-win.ps1" -OutFile "./install-pyenv-win.ps1"; &"./install-pyenv-win.ps1"
```

If you are getting any **UnauthorizedAccess** error as below then start Windows PowerShell with the **Run as administrator** option and run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope LocalMachine`, now re-run the above installation command.

```plaintext
& : File C:\Users\<username>\install-pyenv-win.ps1 cannot be loaded because running scripts is disabled on this system. For
more information, see about_Execution_Policies at https:/go.microsoft.com/fwlink/?LinkID=135170.
At line:1 char:173
+ ... n.ps1" -OutFile "./install-pyenv-win.ps1"; &"./install-pyenv-win.ps1"
+ ~~~~~~~~~~~~~~~~~~~~~~~~~
 + CategoryInfo          : SecurityError: (:) [], PSSecurityException
 + FullyQualifiedErrorId : UnauthorizedAccess
```

For more information on 'digitally signed' or 'Security warning' you can refer to the following issue [#332](https://github.com/pyenv-win/pyenv-win/issues/332).

### Git Commands

The default way to install `pyenv`, it needs git commands you need to install `git/git-bash` for windows

1. If you are using PowerShell or Git Bash use `$HOME` instead of `%USERPROFILE%`.
2. `git clone` using command prompt `git clone https://github.com/pyenv-win/pyenv-win.git "%USERPROFILE%\.pyenv"`
3. [Add System Settings](#add-system-settings)

### `pyenv` zip

Manual installation steps for `pyenv`

If you are using PowerShell or Git Bash use `$HOME` instead of `%USERPROFILE%`

1. Download [pyenv.zip](https://github.com/pyenv-win/pyenv-win/archive/master.zip)
2. Create a `.pyenv` directory using command prompt `mkdir %USERPROFILE%/.pyenv` if not exist
3. Extract and move files to `%USERPROFILE%\.pyenv\`
4. Ensure there is a `bin` folder under `%USERPROFILE%\.pyenv\pyenv-win`
5. [Add System Settings](#add-system-settings)

### Chocolatey

This needs choco commands to install, [installation link](https://chocolatey.org/install)

Chocolatey command `choco install pyenv-win`

Chocolatey page: [pyenv](https://chocolatey.org/packages/pyenv-win)

## Add System Settings

It's an easy way to use PowerShell here

1. Adding `PYENV`, `PYENV_HOME` and `PYENV_ROOT` to your Environment Variables

     ```pwsh
     [System.Environment]::SetEnvironmentVariable('PYENV', "%USERPROFILE%\.pyenv\pyenv-win\", "User")
     [System.Environment]::SetEnvironmentVariable('PYENV_ROOT',$env:USERPROFILE + "%USERPROFILE%\.pyenv\pyenv-win\", "User")
     [System.Environment]::SetEnvironmentVariable('PYENV_HOME',$env:USERPROFILE + "%USERPROFILE%\.pyenv\pyenv-win\", "User")
     ```

2. Now adding the following paths to your USER PATH variable in order to access the `pyenv` command

     ```pwsh
     [System.Environment]::SetEnvironmentVariable('path', "%USERPROFILE%\.pyenv\pyenv-win\bin;" + "%USERPROFILE%\.pyenv\pyenv-win\shims;" + [System.Environment]::GetEnvironmentVariable('path', "User"), "User")
     ```

If for some reason you cannot execute PowerShell command (likely on an organization managed device), type "environment variables for you account" in Windows search bar and open Environment Variables dialog.

You will need to create those three new variables in the System Variables section (bottom half).

| Variable   | Value                           |
|------------|---------------------------------|
| PYENV      | %USERPROFILE%\.pyenv\pyenv-win\ |
| PYENV_HOME | %USERPROFILE%\.pyenv\pyenv-win\ |
| PYENV_ROOT | %USERPROFILE%\.pyenv\pyenv-win\ |

And add two more lines to user variable `Path`.

```plaintext
%USERPROFILE%\.pyenv\pyenv-win\bin
%USERPROFILE%\.pyenv\pyenv-win\shims
```

## Validate installation

1. Reopen the command prompt and run `pyenv --version`
2. Now type `pyenv` to view its usage

If you are getting "**command not found**" error, check the below note and [manually check the settings](#manually-check-the-settings)

For Visual Studio Code, PyCharm or another IDE with a built-in terminal, restart it and check again.

### Manually check the settings

The environment variables to be set:

```plaintext
%USERPROFILE%\.pyenv\pyenv-win\bin
%USERPROFILE%\.pyenv\pyenv-win\shims
```

Ensure all environment variables are properly set with high priority via the GUI:

```plaintext
This PC
   → Properties
      → Advanced system settings
         → Advanced → System Environment Variables...
            → PATH
```

!!! note

    If you are running Windows 10 1905 or newer, you might need to disable the built-in Python launcher via **Start** > **Manage App Execution Aliases** and turning off the **App Installer** aliases for Python.

## Usage

### Update the cached version

Update the cached version database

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
