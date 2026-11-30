import os

class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "cle-secrete-a-changer-en-production"
    )

    ADMIN_USERNAME = os.environ.get(
        "ADMIN_USERNAME",
        "admin"
    )

    ADMIN_PASSWORD_HASH = os.environ.get(
        "ADMIN_PASSWORD_HASH",
        "scrypt:32768:8:1$Ovh0JRzU2btnAeXI$c852f50b87176da87295e28c920d74fd1267d6aaf1165c1cca8c5d7fb66ed3205db19e1e6047461462139bfeaaa2bba88f7aa896931d3c5962b7b82a3c28a7df"
    )