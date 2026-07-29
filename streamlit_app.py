"""Root Streamlit launcher to avoid package shadowing with app/frontend/app.py."""

from __future__ import annotations

from app.frontend.app import main


if __name__ == "__main__":
    main()
