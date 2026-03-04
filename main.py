from app.utils import setup_logging
from app.db import init_db
from app.ui import SpacePlannerApp

def main():
    setup_logging()
    init_db()

    app = SpacePlannerApp()
    app.mainloop()

if __name__ == "__main__":
    main()