import sqlite3


class Store:
    def __init__(self, path="rollouts.db"):
        self.db = sqlite3.connect(path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS rollouts(
            mode TEXT, seed INT, task TEXT, action TEXT,
            reward REAL, abstained INT, usable INT, clips INT)""")

    def log(self, mode, seed, i, reward):
        self.db.execute("INSERT INTO rollouts VALUES(?,?,?,?,?,?,?,?)",
                        (mode, seed, i["task"], i["action"], reward,
                         i["abstained"], i["usable"], i["clips"]))

    def summary(self):
        return self.db.execute("""SELECT mode, task, action, COUNT(*), SUM(abstained),
            AVG(CASE WHEN abstained=0 THEN reward END)
            FROM rollouts GROUP BY mode, task, action ORDER BY task, action, mode""").fetchall()

    def close(self):
        self.db.commit()
        self.db.close()
