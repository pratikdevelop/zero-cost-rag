import os

import random

import subprocess

from datetime import datetime, timedelta



repo = r"C:\Users\prati\Documents\python-app\my-app"

os.chdir(repo)



start_date = datetime(2026, 1, 1)

end_date = datetime(2026, 1, 30)



current = start_date



while current <= end_date:



    commits_per_day = random.randint(1, 10)



    for i in range(commits_per_day):



        with open("data.txt", "a") as f:

            f.write(f"{current} commit {i}\n")



        subprocess.run(["git", "add", "."])



        date_str = current.strftime("%Y-%m-%dT12:00:00")



        env = os.environ.copy()

        env["GIT_AUTHOR_DATE"] = date_str

        env["GIT_COMMITTER_DATE"] = date_str



        subprocess.run(

            ["git", "commit", "-m", "backfill commit"],

            env=env

        )



    current += timedelta(days=1)



subprocess.run(["git", "push", "origin", "main"]) 
