import subprocess
# This is a HIGH severity Bandit issue
subprocess.call("ls", shell=True)

