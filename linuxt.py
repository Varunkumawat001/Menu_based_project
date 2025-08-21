import streamlit as st
import paramiko

def run_ssh():
    # -----------------------------
    # UI Setup
    # -----------------------------
    # st.header(page_title="SSH Command Executor", layout="centered")

    st.markdown("""
        <style>
        .main {background-color: black; padding: 2rem;}
        .title {text-align: center; font-size: 2.5rem; color: white; margin-bottom: 20px;}
        .command-box {border-radius: 12px; background-color: #ffffff; box-shadow: 0 2px 8px rgba(0,0,0,0.1); padding: 1rem;}
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<div class='main'><div class='title'>🔐 SSH Command Executor</div>", unsafe_allow_html=True)

    # -----------------------------
    # SSH Command Function
    # -----------------------------
    def run_ssh_command(host, port, user, passwd, command):
        try:
            client = paramiko.SSHClient()
            client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            client.connect(host, port=port, username=user, password=passwd)
            stdin, stdout, stderr = client.exec_command(command)
            output = stdout.read().decode()
            error = stderr.read().decode()
            client.close()
            return output if output else error, True
        except Exception as e:
            return f"Error: {str(e)}", False

    # -----------------------------
    # Step 1: SSH Login (if not connected)
    # -----------------------------
    if 'connected' not in st.session_state:
        st.session_state['connected'] = False

    if not st.session_state['connected']:
        st.subheader("🔑 SSH Login")

        with st.form("login_form"):
            hostname = st.text_input("Host/IP Address", "")
            port = st.number_input("Port", min_value=1, max_value=65535, value=22)
            username = st.text_input("Username", "")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Connect")

            if submitted:
                result, connected = run_ssh_command(hostname, port, username, password, "echo connected")
                if connected:
                    st.success("✅ Connected successfully to SSH server!")
                    st.session_state['connected'] = True
                    st.session_state['hostname'] = hostname
                    st.session_state['port'] = port
                    st.session_state['username'] = username
                    st.session_state['password'] = password
                    st.experimental_rerun()
                else:
                    st.error(result)

    # -----------------------------
    # Step 2: Show Dashboard (if connected)
    # -----------------------------
    if st.session_state['connected']:

        commands = {
            "Start Apache Server": "sudo systemctl start apache2",
            "Stop Apache Server": "sudo systemctl stop apache2",
            "Restart Apache Server": "sudo systemctl restart apache2",
            "Update System": "sudo apt update && sudo apt upgrade -y",
            "Install Nginx": "sudo apt install nginx -y",
            "Install Docker": "curl -fsSL https://get.docker.com | sh",
            "Show Current Directory": "pwd",
            "List Files": "ls -l",
            "Disk Usage": "df -h",
            "Memory Usage": "free -h",
            "Check Uptime": "uptime",
            "Show Logged In Users": "who",
            "Show System Info": "uname -a",
            "Show Running Processes": "top -b -n1 | head -20",
            "Create New Directory": "mkdir new_folder",
            "Remove Directory": "rm -r new_folder",
            "Check Active Ports": "ss -tuln",
            "Show IP Address": "ip a",
            "Ping Google": "ping -c 4 google.com",
            "Check Apache Status": "sudo systemctl status apache2",
            "List Installed Packages": "dpkg -l",
            "Reboot System": "sudo reboot",
            "Shutdown System": "sudo shutdown now",
            "Install Git": "sudo apt install git -y",
            "Check Firewall Status": "sudo ufw status"
        }

        st.subheader("⚙️ Command Dashboard")

        selected_command = st.selectbox("Choose a predefined command:", list(commands.keys()))
        custom_command = st.text_input("Or enter your own command (optional):", "")

        final_command = custom_command.strip() if custom_command else commands[selected_command]

        if st.button("Run Command"):
            st.markdown("#### 📋 Command Output")
            with st.spinner("Executing SSH command..."):
                output, _ = run_ssh_command(
                    st.session_state['hostname'],
                    st.session_state['port'],
                    st.session_state['username'],
                    st.session_state['password'],
                    final_command
                )
                st.code(output)

        if st.button("🔌 Disconnect"):
            st.session_state['connected'] = False
            st.experimental_rerun()

    st.markdown("</div>", unsafe_allow_html=True)


def companies_using_linux():
    st.markdown("### Companies Using Linux")
    st.write("Linux is widely adopted in enterprises due to its reliability, cost-effectiveness, and flexibility.")

    companies = [
        {"name": "Google", "reason": "Runs custom Linux distributions for scalability and control over server infrastructure."},
        {"name": "Amazon AWS", "reason": "Uses Amazon Linux for optimized cloud hosting with security and stability."},
        {"name": "NASA", "reason": "Relies on Linux for mission-critical systems and space station laptops for security."},
        {"name": "IBM", "reason": "Runs Linux on mainframes for enterprise AI and data workloads."},
        {"name": "Twitter", "reason": "Uses Linux for backend systems to handle high-traffic efficiently."}
    ]
    for c in companies:
        st.success(f"✅ {c['name']}: {c['reason']}")

    st.markdown("**References:**")
    st.markdown("1. https://opensource.com/article/19/6/companies-use-linux")
    st.markdown("2. https://www.redhat.com/en/topics/linux/why-choose-linux")


def gui_programs_commands():
    st.markdown("### GUI Programs & Their Underlying Linux Commands")
    st.write("Many Linux GUI applications are front-ends to command-line tools.")

    gui_map = {
        "Gedit": "gedit filename.txt",
        "File Roller": "tar/gzip/unzip depending on archive type",
        "GNOME Terminal": "bash or default shell",
        "System Monitor": "ps, top, kill for process management",
        "Nautilus": "cp, mv, rm, mkdir for file operations"
    }
    for prog, cmd in gui_map.items():
        st.info(f"🖥️ {prog} → CLI equivalent: {cmd}")

    st.markdown("**References:**")
    st.markdown("1. https://help.gnome.org/users/")
    st.markdown("2. https://wiki.archlinux.org/title/List_of_applications")


def change_program_icon():
    st.markdown("### 🖼️ How to Change a Program Icon in Linux")

    st.write(
        "In Linux desktop environments (like GNOME, KDE), application launchers are stored as `.desktop` files. These define the app name, icon, command, etc.")

    st.markdown("#### 📝 Steps to Change the Icon:")

    st.write("1. **Locate the `.desktop` file:**")
    st.code("Example: /usr/share/applications/appname.desktop", language="bash")

    st.write("2. **Open the file in a text editor with root permissions:**")
    st.code("sudo nano /usr/share/applications/appname.desktop", language="bash")

    st.write("3. **Find the line starting with `Icon=` and replace the path:**")
    st.code("Icon=/full/path/to/your/new/icon.png")

    st.write("4. **Save and exit the file.**")
    st.write("   - In `nano`, press `CTRL+O`, then `ENTER`, and `CTRL+X` to exit.")

    st.write("5. **Refresh your desktop or reboot if the icon doesn't update immediately.**")

    st.markdown("#### 🔗 References:")
    st.markdown("1. [Arch Wiki: Desktop entries](https://wiki.archlinux.org/title/Desktop_entries)")
    st.markdown(
        "2. [Ask Ubuntu: Change application icon](https://askubuntu.com/questions/15457/how-do-i-change-an-application-icon)")


def install_gui_interface():
    st.markdown("### 🖥️ How to Install More GUI Interfaces in Linux")
    st.write("Linux allows you to use different desktop environments (DEs) such as KDE, XFCE, and Cinnamon. Here's how you can install them using the terminal.")

    st.markdown("#### 📋 Steps:")

    st.write("1. **Update your system packages (recommended):")
    st.code("sudo apt update && sudo apt upgrade", language="bash")

    st.write("2. **Choose and install one of the desktop environments:**")
    st.code("KDE:       sudo apt install -y kubuntu-desktop\nXFCE:      sudo apt install -y xfce4\nCinnamon:  sudo apt install -y cinnamon-desktop-environment", language="bash")

    st.write("3. **During installation, you may be asked to select a display manager (like gdm3 or lightdm). Choose one and continue.**")

    st.write("4. **Once installed, reboot your system:**")
    st.code("sudo reboot", language="bash")

    st.write("5. **At the login screen, select your new desktop environment before logging in.**")

    st.markdown("#### 🔗 References:")
    st.markdown("1. [Arch Wiki: Linux console](https://wiki.archlinux.org/title/Linux_console)")
    st.markdown("2. [Arch Wiki: Desktop environment](https://wiki.archlinux.org/title/Desktop_environment)")



def ctrl_signals_instructions():
    st.markdown("### Understanding Ctrl+C and Ctrl+Z in Linux")

    # Ctrl+C Section
    st.markdown("#### Ctrl+C (SIGINT)")
    st.write("1. Ctrl+C sends the SIGINT (Signal Interrupt) to a process, usually stopping it.")
    st.code("kill -SIGINT <pid>\n# or\nkill -2 <pid>   # since SIGINT is signal number 2", language="bash")
    st.write("3. To find the process ID (PID):")
    st.code("ps aux | grep <process_name>", language="bash")
    st.write("4. This is equivalent to pressing Ctrl+C in the terminal running that process.")

    st.markdown("**References for Ctrl+C:**")
    st.markdown("- https://man7.org/linux/man-pages/man7/signal.7.html")
    st.markdown("- https://tldp.org/LDP/GNU-Linux-Tools-Summary/html/x11655.htm")

    # Ctrl+Z Section
    st.markdown("#### Ctrl+Z (SIGTSTP)")
    st.write("1. Ctrl+Z sends the SIGTSTP (Signal Stop) to a process, pausing it.")
    st.code("kill -SIGTSTP <pid>\n# or\nkill -20 <pid>   # since SIGTSTP is signal number 20", language="bash")
    st.write("3. To find the process ID (PID):")
    st.code("ps aux | grep <process_name>", language="bash")
    st.write("4. After pausing, you can resume the process with:")
    st.code("fg   # resume in foreground\nbg   # resume in background", language="bash")

    st.markdown("**References for Ctrl+Z:**")
    st.markdown("- https://man7.org/linux/man-pages/man7/signal.7.html")
    st.markdown("- https://tldp.org/LDP/GNU-Linux-Tools-Summary/html/x11655.htm")

def send_email_whatsapp_tweet_sms():
    st.markdown("### How to Send Email from Linux Terminal")
    st.write("1. Install the required package:")
    st.code("Debian/Ubuntu: sudo apt install mailutils\nRedHat/CentOS: sudo yum install mailx", language="bash")
    st.write("2. Use the command format:")
    st.code('echo "Email body here" | mail -s "Subject here" recipient@example.com', language="bash")
    st.write("3. Ensure your system's mail service (Postfix/Sendmail) is configured for outgoing emails.")
    st.write("4. For mutt, install it:")
    st.code("sudo apt install mutt", language="bash")
    st.write("Then run:")
    st.code('echo "Body" | mutt -s "Subject" recipient@example.com', language="bash")

    st.markdown("**References:**")
    st.markdown("1. https://linuxhint.com/send-email-linux-terminal/")
    st.markdown("2. https://man7.org/linux/man-pages/man1/mail.1.html")

    st.markdown("### How to Post a Tweet from Linux Terminal")
    st.write("1. Install the 't' command-line Twitter client:")
    st.code("gem install t", language="bash")
    st.write("2. Authorize it with your Twitter account:")
    st.code("t authorize", language="bash")
    st.write("3. Post a tweet using:")
    st.code('t update "This is my tweet from Linux terminal"', language="bash")
    st.write("4. Ensure you have Ruby and the Twitter API credentials set up.")

    st.markdown("**References:**")
    st.markdown("1. https://github.com/sferik/t")
    st.markdown("2. https://developer.twitter.com/en/docs")

    st.markdown("### How to Send SMS from Linux Terminal")
    st.write("1. Install Gammu:")
    st.code("Debian/Ubuntu: sudo apt install gammu\nRedHat/CentOS: sudo yum install gammu", language="bash")
    st.write("2. Configure Gammu by editing ~/.gammurc or running:")
    st.code("gammu-config", language="bash")
    st.write("3. Send an SMS using:")
    st.code('echo "Your message here" | gammu sendsms TEXT +1234567890', language="bash")
    st.write("4. You must have a compatible phone or modem connected to your system.")

    st.markdown("**References:**")
    st.markdown("1. https://wammu.eu/gammu/")
    st.markdown("2. https://linuxhint.com/send-sms-linux-terminal/")
