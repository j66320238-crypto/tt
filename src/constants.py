from os.path import abspath, dirname, join

# Repo root (src/ ke upar wala folder). Paths isi se bante hain taaki script
# kisi bhi directory se chalao, files hamesha sahi jagah milen (koi error nahi).
ROOT = dirname(dirname(abspath(__file__)))

# Main (farming) profile — yahan Microsoft login save hota hai.
USER_DATA_DIR = join(ROOT, "data-dir")

PROFILE_NAME = "Default"
