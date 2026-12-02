from studytracker.app import main

import subprocess
user_input = "test"
# Concatenating strings triggers High severity command injection warning
subprocess.call("ping " + user_input, shell=True)

GITHUB_TOKEN = "ghp_16C7e42F292c6912E7710c838347Ae178B4a"

if __name__ == "__main__":
    main()
