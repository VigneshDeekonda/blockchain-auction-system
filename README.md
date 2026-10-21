# 🏛️ Decentralized Blockchain Auction System

An academic blockchain implementation demonstrating cryptographic trust, immutability, and transparent decentralized bidding.

---

## 🌟 Key Features

- **SHA-256 Cryptographic Chaining**: Every bid is sealed in an immutable block with a SHA-256 hash pointer to the previous block.
- **Genesis Block & Mining**: Auto-initializes with a Genesis Block and dynamically mines new blocks upon bid acceptance.
- **Chain Integrity Verification**: Continuously verifies cryptographic proofs across all historical blocks.
- **Live Academic Tamper Demonstration**: Built-in interactive tool to show professors how blockchain immediately detects altered transaction data.
- **Web UI & Desktop GUI**:
  - `app.py`: Modern responsive web application (deployable anywhere with a single link).
  - `gui.py`: Tkinter desktop client for offline/local demonstrations.

---

## 🚀 How to Run Locally

1. **Clone or Download Repository**:
   ```bash
   git clone <your-repo-link>
   cd blockchain_project
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Web Application**:
   ```bash
   python -m streamlit run app.py
   ```
   *The web application will automatically open in your default browser at `http://localhost:8501`.*

---

## 🌐 Deploy Free to Streamlit Community Cloud (To Get a Public Link)

Follow these quick steps to get a free live URL (e.g., `https://your-auction-project.streamlit.app`) to share with your professor:

### Step 1: Push Code to GitHub
1. Create a free account at [GitHub](https://github.com) if you haven't already.
2. Create a new repository named `blockchain-auction-system`.
3. In this project folder, run:
   ```bash
   git init
   git add .
   git commit -m "Initial commit of Blockchain Auction Web Project"
   git branch -M main
   git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/blockchain-auction-system.git
   git push -u origin main
   ```

### Step 2: Deploy on Streamlit Cloud (100% Free)
1. Go to **[share.streamlit.io](https://share.streamlit.io)** and log in with your GitHub account.
2. Click **"New app"**.
3. Select:
   - **Repository**: `<YOUR_GITHUB_USERNAME>/blockchain-auction-system`
   - **Branch**: `main`
   - **Main file path**: `app.py`
4. Click **"Deploy!"**.
5. Within 1–2 minutes, Streamlit will give you your live URL (e.g., `https://blockchain-auction.streamlit.app`).

**Send this link to your professor!** They can test placing bids, inspecting blocks, and verifying the chain from their phone, tablet, or laptop.

---

## 📐 Blockchain Architecture

| Component | Implementation | Description |
|---|---|---|
| **Hashing Algorithm** | SHA-256 | Computes 256-bit cryptographic digest of block content |
| **Genesis Block** | Index #1 | Initial reference block with `previous_hash = "0"` |
| **Transaction Structure** | JSON-encoded | `{"bidder": str, "amount": float, "timestamp": float}` |
| **Validation** | `is_valid()` | Traverses chain checking both internal hash and pointer consistency |
