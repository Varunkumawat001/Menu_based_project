import os
import git
import streamlit as st
import subprocess
import requests
import shutil


def push_to_existing_github_repo(folder_path, github_repo_name, token, username, file_name, commit_message):
    try:
        # Step 1: Create folder if it doesn't exist
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            st.info(f"📁 Folder created at: {folder_path}")
        else:
            st.info(f"📁 Using existing folder: {folder_path}")

        # Step 2: Move uploaded file into the folder
        destination_file = os.path.join(folder_path, file_name)
        os.rename(file_name, destination_file)

        # Step 3: Initialize local Git repo
        repo = git.Repo.init(folder_path)

        # Step 4: Add and commit the file
        repo.index.add([destination_file])
        repo.index.commit(commit_message)

        # Step 5: Set remote and push
        remote_url = f"https://{token}@github.com/{username}/{github_repo_name}.git"

        if 'origin' in repo.remotes:
            repo.delete_remote('origin')
        origin = repo.create_remote('origin', remote_url)

        origin.push(refspec='master:master')
        st.success("🚀 File pushed to GitHub successfully!")

    except Exception as e:
        st.error(f"❌ Error: {e}")


def run_git_workflow(folder_path, repo_name, github_user, github_token):
    import shutil
    import subprocess
    import os
    import streamlit as st

    original_cwd = os.getcwd()

    def run_cmd(cmd, cwd=folder_path, check=True, timeout=20):
        """Run a shell command with logging and timeout."""
        st.write(f"▶ Running: {' '.join(cmd)}")
        try:
            result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=check, timeout=timeout)
            if result.stdout.strip():
                st.write(result.stdout)
            if result.stderr.strip():
                st.write(result.stderr)
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            st.error(f"⏳ Timeout: {' '.join(cmd)} took too long (> {timeout}s)")
            raise
        except subprocess.CalledProcessError as e:
            st.error(f"❌ Command failed: {e.stderr or e}")
            if not check:
                return ""
            raise

    try:
        # 1. Ensure folder exists
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            st.success(f"📁 Folder created at: {folder_path}")

        repo_url = f"https://{github_user}:{github_token}@github.com/{github_user}/{repo_name}.git"

        # 2. Check if folder is a git repo
        is_git_repo = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=folder_path,
            capture_output=True,
            text=True
        ).returncode == 0

        # 3. Clone if needed
        if not is_git_repo:
            if os.listdir(folder_path):
                st.warning("⚠️ Folder not empty and not a git repo. Clearing folder before clone...")
                shutil.rmtree(folder_path)
                os.makedirs(folder_path)
            try:
                run_cmd(["git", "clone", repo_url, "."], timeout=40)
                st.success("✅ Repository cloned successfully.")
            except subprocess.CalledProcessError:
                st.error("❌ Clone failed — check if the repo exists, is private, or token is valid.")
                return
        else:
            st.info("📌 Git repo detected — pulling latest changes.")
            run_cmd(["git", "fetch", "--all"], check=False)
            run_cmd(["git", "pull"], check=False)

        # Helper: safe branch switch/create
        def safe_checkout(branch_name, base_branch=None):
            current_branch = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"])
            if current_branch == branch_name:
                return

            local_branch = run_cmd(["git", "branch", "--list", branch_name])
            remote_branch = run_cmd(["git", "ls-remote", "--heads", "origin", branch_name])

            if local_branch:
                run_cmd(["git", "checkout", branch_name])
            elif remote_branch:
                run_cmd(["git", "fetch", "origin", branch_name])
                run_cmd(["git", "checkout", branch_name])
            else:
                base = base_branch if base_branch else "HEAD"
                run_cmd(["git", "checkout", "-b", branch_name, base])
                run_cmd(["git", "push", "-u", "origin", branch_name])

        # 4. Ensure main exists
        safe_checkout("main")

        # 5. Create and switch to feature1
        safe_checkout("feature1", base_branch="main")

        # 6. Create demo.txt
        file_path = os.path.join(folder_path, "demo.txt")
        with open(file_path, "a") as f:
            f.write("This is a new change in feature1 branch.\n")

        # 7. Commit and push feature1
        run_cmd(["git", "add", "."])
        run_cmd(["git", "commit", "-m", "Added changes in feature1"], check=False)
        run_cmd(["git", "push", "-u", "origin", "feature1"], check=False)

        # 8. Merge into main
        safe_checkout("main")
        run_cmd(["git", "pull"], check=False)
        run_cmd(["git", "merge", "feature1", "--no-ff"], check=False)
        run_cmd(["git", "push"], check=False)

    except Exception as e:
        st.error(f"❌ Error: {e}")
    finally:
        os.chdir(original_cwd)

def run_git_fork_clone_pr_workflow(folder_path, original_repo, repo_name, github_user, github_token):


    original_cwd = os.getcwd()

    def run_cmd(cmd, cwd=folder_path, check=True, timeout=30):
        st.write(f"▶ Running: {' '.join(cmd)}")
        try:
            result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=check, timeout=timeout)
            if result.stdout.strip():
                st.code(result.stdout)
            if result.stderr.strip():
                st.warning(result.stderr)
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            st.error(f"⏳ Timeout running: {' '.join(cmd)}")
            raise
        except subprocess.CalledProcessError as e:
            st.error(f"❌ Command failed: {e.stderr or e}")
            if not check:
                return ""
            raise

    try:
        # 1. Fork the repository using GitHub API
        st.info("🔄 Forking the repository...")
        fork_url = f"https://api.github.com/repos/{original_repo}/forks"
        r = requests.post(fork_url, headers={
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github.v3+json"
        })
        if r.status_code not in (200, 202):
            st.error(f"❌ Fork failed: {r.status_code} {r.text}")
            return
        st.success("✅ Repository forked successfully.")

        # 2. Prepare local folder
        if os.path.exists(folder_path):
            if os.listdir(folder_path):
                st.warning("⚠️ Folder not empty. Clearing before cloning...")
                shutil.rmtree(folder_path)
        os.makedirs(folder_path, exist_ok=True)

        # 3. Clone your fork
        repo_url = f"https://{github_user}:{github_token}@github.com/{github_user}/{repo_name}.git"
        run_cmd(["git", "clone", repo_url, "."], timeout=60)
        st.success("✅ Fork cloned locally.")

        # 4. Add upstream remote to original repo
        upstream_url = f"https://github.com/{original_repo}.git"
        run_cmd(["git", "remote", "add", "upstream", upstream_url], check=False)
        st.info("🔗 Upstream remote added.")

        # 5. Sync fork with upstream main branch
        run_cmd(["git", "fetch", "upstream"], check=False)
        run_cmd(["git", "checkout", "main"], check=False)
        run_cmd(["git", "merge", "upstream/main"], check=False)
        run_cmd(["git", "push", "origin", "main"], check=False)
        st.success("✅ Fork synced with upstream.")

        # 6. Create a new branch for your change
        run_cmd(["git", "checkout", "-b", "feature-contribution"], check=False)

        # 7. Make a change
        file_path = os.path.join(folder_path, "contribution.txt")
        with open(file_path, "a") as f:
            f.write("This is a contribution to the project.\n")

        # 8. Commit and push change
        run_cmd(["git", "add", "."])
        run_cmd(["git", "commit", "-m", "Added contribution file"], check=False)
        run_cmd(["git", "push", "-u", "origin", "feature-contribution"], check=False)
        st.success("✅ Changes pushed to your fork.")

        # 9. Create a Pull Request
        st.info("📤 Creating Pull Request to the original repository...")
        pr_url = f"https://api.github.com/repos/{original_repo}/pulls"
        pr_data = {
            "title": "My Contribution",
            "head": f"{github_user}:feature-contribution",
            "base": "main",
            "body": "This is my contribution to the project."
        }
        pr_response = requests.post(pr_url, json=pr_data, headers={
            "Authorization": f"token {github_token}",
            "Accept": "application/vnd.github.v3+json"
        })

        if pr_response.status_code in (200, 201):
            pr_json = pr_response.json()
            st.success(f"✅ Pull Request created: {pr_json.get('html_url')}")
            st.markdown(f"[View PR]({pr_json.get('html_url')})")
        else:
            st.error(f"❌ Failed to create PR: {pr_response.status_code} {pr_response.text}")

    except Exception as e:
        st.error(f"❌ Error: {e}")
    finally:
        os.chdir(original_cwd)



