This page contains the download URL, information about system requirements, and instructions on how to install Docker Desktop for Windows.

- [Docker Desktop for Windows - x86_64](https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe?utm_source=docker&utm_medium=webreferral&utm_campaign=docs-driven-download-win-amd64)
- [Docker Desktop for Windows - Arm (Beta)](https://desktop.docker.com/win/main/arm64/Docker%20Desktop%20Installer.exe?utm_source=docker&utm_medium=webreferral&utm_campaign=docs-driven-download-win-arm64)

## System requirements

!!! tip

    **Should I use Hyper-V or WSL?**

    Docker Desktop's functionality remains consistent on both WSL and Hyper-V, without a preference for either architecture. Hyper-V and WSL have their own advantages and disadvantages, depending on your specific set up and your planned use case.

=== "WSL 2 backend"

    - WSL version 1.1.3.0 or later.
    - Windows 11 64-bit: Home or Pro version 21H2 or higher, or Enterprise or Education version 21H2 or higher.
    - Windows 10 64-bit:
        - We recommend Home or Pro 22H2 (build 19045) or higher, or Enterprise or Education 22H2 (build 19045) or higher.
        - Minimum required is Home or Pro 21H2 (build 19044) or higher, or Enterprise or Education 21H2 (build 19044) or higher.
    - Turn on the WSL 2 feature on Windows. For detailed instructions, refer to the [Microsoft documentation](https://docs.microsoft.com/en-us/windows/wsl/install-win10).
    - The following hardware prerequisites are required to successfully run WSL 2 on Windows 10 or Windows 11:
        - 64-bit processor with [Second Level Address Translation (SLAT)](https://en.wikipedia.org/wiki/Second_Level_Address_Translation)
        - 4GB system RAM
        - Enable hardware virtualization in BIOS. For more information, see [Virtualization](https://docs.docker.com/desktop/troubleshoot/topics/#virtualization).

    For more information on setting up WSL 2 with Docker Desktop, see [WSL](https://docs.docker.com/desktop/wsl/).

    !!! note

        Docker only supports Docker Desktop on Windows for those versions of Windows that are still within [Microsoft’s servicing timeline](https://docs.docker.com/desktop/install/windows-install/#:~:text=Microsoft%E2%80%99s%20servicing%20timeline). Docker Desktop is not supported on server versions of Windows, such as Windows Server 2019 or Windows Server 2022. For more information on how to run containers on Windows Server, see [Microsoft's official documentation](https://docs.docker.com/desktop/install/windows-install/#install-interactively:~:text=Microsoft%27s%20official%20documentation).

    !!! info "Important"

        To run Windows containers, you need Windows 10 or Windows 11 Professional or Enterprise edition. Windows Home or Education editions only allow you to run Linux containers.


=== "x86_64 Hyper-V backend"

    - Windows 11 64-bit: Home or Pro version 21H2 or higher, or Enterprise or Education version 21H2 or higher.
    - Windows 10 64-bit:
        - Home or Pro 22H2 (build 19045) or higher, or Enterprise or Education 22H2 (build 19045) or higher is recommended.
        - Minimum required is Home or Pro 21H2 (build 19044) or higher, or Enterprise or Education 21H2 (build 19044) or higher.
    - Turn on Hyper-V and Containers Windows features.
    - The following hardware prerequisites are required to successfully run Client Hyper-V on Windows 10:
        - 64 bit processor with [Second Level Address Translation (SLAT)](https://docs.docker.com/desktop/install/windows-install/#where-to-go-next:~:text=Second%20Level%20Address%20Translation%20(SLAT))
        - 4GB system RAM
        - Turn on BIOS-level hardware virtualization support in the BIOS settings. For more information, see [Virtualization](https://docs.docker.com/desktop/troubleshoot/topics/#virtualization).

    !!! note

        Docker only supports Docker Desktop on Windows for those versions of Windows that are still within [Microsoft’s servicing timeline](https://support.microsoft.com/en-us/help/13853/windows-lifecycle-fact-sheet). Docker Desktop is not supported on server versions of Windows, such as Windows Server 2019 or Windows Server 2022. For more information on how to run containers on Windows Server, see [Microsoft's official documentation](https://docs.docker.com/desktop/install/windows-install/#where-to-go-next:~:text=Microsoft%27s%20official%20documentation).

    !!! info Important

        To run Windows containers, you need Windows 10 or Windows 11 Professional or Enterprise edition. Windows Home or Education editions only allow you to run Linux containers.


=== "WSL 2 backend, Arm (Beta)"

    - WSL version 1.1.3.0 or later.
    - Windows 11 64-bit: Home or Pro version 21H2 or higher, or Enterprise or Education version 21H2 or higher.
    - Windows 10 64-bit:
        - Home or Pro 22H2 (build 19045) or higher, or Enterprise or Education 22H2 (build 19045) or higher is recommended.
        - Minimum required is Home or Pro 21H2 (build 19044) or higher, or Enterprise or Education 21H2 (build 19044) or higher.
    - Turn on the WSL 2 feature on Windows. For detailed instructions, refer to the [Microsoft documentation](https://docs.docker.com/desktop/install/windows-install/#where-to-go-next:~:text=Microsoft%20documentation).
    - The following hardware prerequisites are required to successfully run WSL 2 on Windows 10 or Windows 11:
        - 64-bit processor with [Second Level Address Translation (SLAT)](https://en.wikipedia.org/wiki/Second_Level_Address_Translation)
        - 4GB system RAM
        - Enable hardware virtualization in BIOS. For more information, see [Virtualization](https://docs.docker.com/desktop/install/windows-install/#where-to-go-next:~:text=more%20information%2C%20see-,Virtualization,-.).

    !!! info Important

        Windows containers are not supported.

Containers and images created with Docker Desktop are shared between all user accounts on machines where it is installed. This is because all Windows accounts use the same VM to build and run containers. Note that it is not possible to share containers and images between user accounts when using the Docker Desktop WSL 2 backend.

Running Docker Desktop inside a VMware ESXi or Azure VM is supported for Docker Business customers. It requires enabling nested virtualization on the hypervisor first. For more information, see [Running Docker Desktop in a VM or VDI environment](https://docs.docker.com/desktop/vm-vdi/).

??? tip "How do I switch between Windows and Linux containers?"

    From the Docker Desktop menu, you can toggle which daemon (Linux or Windows) the Docker CLI talks to. Select **Switch to Windows** containers to use Windows containers, or select **Switch to Linux** containers to use Linux containers (the default).

    For more information on Windows containers, refer to the following documentation:

    - Microsoft documentation on [Windows containers](https://docs.microsoft.com/en-us/virtualization/windowscontainers/about/index).
    - [Build and Run Your First Windows Server Container (Blog Post)](https://www.docker.com/blog/build-your-first-docker-windows-server-container/) gives a quick tour of how to build and run native Docker Windows containers on Windows 10 and Windows Server 2016 evaluation releases.
    - [Getting Started with Windows Containers (Lab)](https://docs.docker.com/desktop/install/windows-install/#where-to-go-next:~:text=Getting%20Started%20with%20Windows%20Containers%20(Lab)) shows you how to use the MusicStore application with Windows containers. The [MusicStore](https://docs.docker.com/desktop/install/windows-install/#where-to-go-next:~:text=to%20use%20the-,MusicStore,-application%20with%20Windows) is a standard .NET application and, [forked here to use containers](https://docs.docker.com/desktop/install/windows-install/#install-interactively:~:text=forked%20here%20to%20use%20containers), is a good example of a multi-container application.
    - To understand how to connect to Windows containers from the local host, see [I want to connect to a container from Windows](https://docs.docker.com/desktop/install/windows-install/#install-interactively:~:text=I%20want%20to%20connect%20to%20a%20container%20from%20Windows).

    !!! note

        When you switch to Windows containers, Settings only shows those tabs that are active and apply to your Windows containers.

    If you set proxies or daemon configuration in Windows containers mode, these apply only on Windows containers. If you switch back to Linux containers, proxies and daemon configurations return to what you had set for Linux containers. Your Windows container settings are retained and become available again when you switch back.

## Install Docker Desktop on Windows

1. Download the installer using the download button at the top of the page, or from the [release notes](https://docs.docker.com/desktop/release-notes/).
2. Double-click `Docker Desktop Installer.exe` to run the installer. By default, Docker Desktop is installed at `C:\Program Files\Docker\Docker`.
3. When prompted, ensure the Use **WSL 2 instead of Hyper-V** option on the Configuration page is selected or not depending on your choice of backend.

     If your system only supports one of the two options, you won't be able to select which backend to use.

4. Follow the instructions on the installation wizard to authorize the installer and proceed with the install.
5. When the installation is successful, select **Close** to complete the installation process.
6. [Start Docker Desktop](#start-docker-desktop).

If your administrator account is different to your user account, you must add the user to the docker-users group:

1. Run **Computer Management** as an **administrator**.
2. Navigate to **Local Users and Groups** > **Groups** > **docker-users**.
3. Right-click to add the user to the group.
4. Sign out and sign back in for the changes to take effect.

## Start Docker Desktop

Docker Desktop does not start automatically after installation. To start Docker Desktop:

1. Search for Docker, and select Docker Desktop in the search results.
2. The Docker menu displays the Docker Subscription Service Agreement.

     Here’s a summary of the key points:

     - Docker Desktop is free for small businesses (fewer than 250 employees AND less than $10 million in annual revenue), personal use, education, and non-commercial open source projects.
     - Otherwise, it requires a paid subscription for professional use.
     - Paid subscriptions are also required for government entities.
     - The Docker Pro, Team, and Business subscriptions include commercial use of Docker Desktop.

3. Select Accept to continue. Docker Desktop starts after you accept the terms.

     Note that Docker Desktop won't run if you do not agree to the terms. You can choose to accept the terms at a later date by opening Docker Desktop.
