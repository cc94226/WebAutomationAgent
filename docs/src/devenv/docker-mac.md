This page contains download URLs, information about system requirements, and instructions on how to install Docker Desktop for Mac.

- [Docker Desktop for Mac with Apple Silicon](https://desktop.docker.com/mac/main/arm64/Docker.dmg?utm_source=docker&utm_medium=webreferral&utm_campaign=docs-driven-download-mac-arm64)
- [Docker Desktop for Mac with Intel chip](https://desktop.docker.com/mac/main/amd64/Docker.dmg?utm_source=docker&utm_medium=webreferral&utm_campaign=docs-driven-download-mac-amd64)

## System requirements

=== "Mac with Intel chip"

    - A supported version of macOS.

        !!! info "Important"

            Docker supports Docker Desktop on the most recent versions of macOS. That is, the current release of macOS and the previous two releases. As new major versions of macOS are made generally available, Docker stops supporting the oldest version and supports the newest version of macOS (in addition to the previous two releases).

     - At least 4 GB of RAM.

=== "Mac with Apple silicon"

    - A supported version of macOS.

        !!! info "Important"

            Docker supports Docker Desktop on the most recent versions of macOS. That is, the current release of macOS and the previous two releases. As new major versions of macOS are made generally available, Docker stops supporting the oldest version and supports the newest version of macOS (in addition to the previous two releases).

    - At least 4 GB of RAM.
    - For the best experience, it's recommended that you install Rosetta 2. There is no longer a hard requirement to install Rosetta 2, however there are a few optional command line tools that still require Rosetta 2 when using Darwin/AMD64. See [Known issues](https://docs.docker.com/desktop/install/mac-install/#:~:text=Darwin/AMD64.%20See-,Known%20issues,-.%20To%20install%20Rosetta). To install Rosetta 2 manually from the command line, run the following command:
      ```bash
      softwareupdate --install-rosetta
      ```

## Install and run Docker Desktop on Mac

1. Download the installer using the download buttons at the top of the page, or from the [release notes](https://docs.docker.com/desktop/install/mac-install/#:~:text=or%20from%20the-,release%20notes,-.).
2. Double-click `Docker.dmg` to open the installer, then drag the Docker icon to the **Applications** folder. By default, Docker Desktop is installed at `/Applications/Docker.app`.
3. Double-click `Docker.app` in the **Applications** folder to start Docker.
4. The Docker menu displays the Docker Subscription Service Agreement.

     Here’s a summary of the key points:

     - Docker Desktop is free for small businesses (fewer than 250 employees AND less than $10 million in annual revenue), personal use, education, and non-commercial open source projects.
     - Otherwise, it requires a paid subscription for professional use.
     - Paid subscriptions are also required for government entities.
     - Docker Pro, Team, and Business subscriptions include commercial use of Docker Desktop.

5. Select **Accept** to continue.

     Note that Docker Desktop won't run if you do not agree to the terms. You can choose to accept the terms at a later date by opening Docker Desktop.

     For more information, see [Docker Desktop Subscription Service Agreement](https://docs.docker.com/desktop/install/mac-install/#:~:text=Docker%20Desktop%20Subscription%20Service%20Agreement). It is recommended that you also read the [FAQs](https://docs.docker.com/desktop/install/mac-install/#:~:text=also%20read%20the-,FAQs,-.).

6. From the installation window, select either:

     - **Use recommended settings (Requires password)**. This lets Docker Desktop automatically set the necessary configuration settings.
     - **Use advanced settings**. You can then set the location of the Docker CLI tools either in the system or user directory, enable the default Docker socket, and enable privileged port mapping. See [Settings](https://docs.docker.com/desktop/install/mac-install/#:~:text=port%20mapping.%20See-,Settings,-%2C%20for%20more%20information), for more information and how to set the location of the Docker CLI tools.

7. Select **Finish**. If you have applied any of the previous configurations that require a password in step 6, enter your password to confirm your choice.
