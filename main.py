import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui.wizard_app import GpsTBCWizardApp

if __name__ == "__main__":
    app = GpsTBCWizardApp()
    app.mainloop()
