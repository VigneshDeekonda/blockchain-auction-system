import datetime
import json
import time
import streamlit as st
from PIL import Image

from auction import Auction

# ─────────────────────────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Blockchain Auction System",
    page_icon="⛓️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# Custom CSS for Modern, Premium Styling
# ─────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* Metric Card Styling */
    div[data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 14px 18px;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    div[data-testid="stMetricLabel"] > div {
        font-weight: 600;
        color: #475569;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    div[data-testid="stMetricValue"] > div {
        font-weight: 700;
        color: #0f172a;
    }

    /* Block Card Styling in Explorer */
    .block-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 5px solid #4f46e5;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.04);
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .block-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        border-bottom: 1px solid #f1f5f9;
        padding-bottom: 6px;
    }
    .block-title {
        font-weight: 700;
        font-size: 1.1rem;
        color: #1e293b;
    }
    .hash-badge {
        font-family: 'Consolas', 'Courier New', monospace;
        font-size: 0.82rem;
        background: #f1f5f9;
        padding: 3px 8px;
        border-radius: 6px;
        color: #334155;
        word-break: break-all;
    }
    .hash-label {
        font-size: 0.78rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
    }
    .chain-link {
        text-align: center;
        font-size: 1.4rem;
        color: #6366f1;
        margin: -6px 0 8px 0;
    }
    .status-badge-valid {
        background-color: #dcfce7;
        color: #166534;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }
    .status-badge-tampered {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        display: inline-block;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────
# Session State Initialization
# ─────────────────────────────────────────────────────────────
if "auction" not in st.session_state:
    st.session_state.auction = Auction()

if "item_name" not in st.session_state:
    st.session_state.item_name = "Genesis Rare Digital Artwork #001"

if "item_description" not in st.session_state:
    st.session_state.item_description = (
        "Verified digital collectible registered on our decentralized ledger. "
        "Each bid is timestamped, cryptographically linked with SHA-256, and tamper-evident."
    )

if "starting_bid" not in st.session_state:
    st.session_state.starting_bid = 50.0

if "uploaded_image" not in st.session_state:
    st.session_state.uploaded_image = None

auction = st.session_state.auction

# ─────────────────────────────────────────────────────────────
# Sidebar Controls
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Auction Management")
    st.caption("College Final / Term Project Demo")

    st.markdown("---")
    st.subheader("Item Configuration")
    item_title = st.text_input("Item Title", value=st.session_state.item_name)
    st.session_state.item_name = item_title

    item_desc = st.text_area(
        "Item Description", value=st.session_state.item_description, height=90
    )
    st.session_state.item_description = item_desc

    uploaded_file = st.file_uploader(
        "Upload Item Image (Optional)", type=["png", "jpg", "jpeg"]
    )
    if uploaded_file is not None:
        st.session_state.uploaded_image = Image.open(uploaded_file)

    st.markdown("---")
    st.subheader("Auction State")

    if not auction.auction_ended:
        st.success("🟢 Auction Status: ACTIVE")
        if st.button("⏹️ End Auction Now", use_container_width=True, type="primary"):
            auction.end_auction()
            st.rerun()
    else:
        st.error("🔴 Auction Status: CLOSED")
        winner, win_amt = auction.get_winner()
        if winner:
            st.info(f"🏆 Winner: **{winner}** at **${win_amt:,.2f}**")
        else:
            st.info("No bids were placed.")

        if st.button("🔄 Reset / Start New Auction", use_container_width=True):
            st.session_state.auction = Auction()
            st.session_state.uploaded_image = None
            st.rerun()

    st.markdown("---")
    st.markdown(
        """
        ### 👨‍🏫 Evaluation Info
        - **Algorithm**: SHA-256 Cryptographic Chaining
        - **Consensus / Order**: Sequential Timestamped Proof
        - **Data Integrity**: Full Chain Validation
        """
    )

# ─────────────────────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────────────────────
col_head1, col_head2 = st.columns([3, 1])
with col_head1:
    st.title("🏛️ Decentralized Blockchain Auction System")
    st.write(
        "A verifiable, tamper-resistant auction platform where each bid is appended as an immutable block on a custom blockchain."
    )
with col_head2:
    is_valid = auction.blockchain.is_valid()
    st.write("")
    if is_valid:
        st.markdown(
            '<div style="text-align:right;"><span class="status-badge-valid">🛡️ Blockchain: VALID & SECURE</span></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div style="text-align:right;"><span class="status-badge-tampered">⚠️ Blockchain: TAMPER DETECTED</span></div>',
            unsafe_allow_html=True,
        )

st.markdown("---")

# ─────────────────────────────────────────────────────────────
# Key Metrics Banner
# ─────────────────────────────────────────────────────────────
metric1, metric2, metric3, metric4 = st.columns(4)

with metric1:
    st.metric(
        label="Highest Bid",
        value=f"${auction.current_highest_bid:,.2f}"
        if auction.current_highest_bid > 0
        else "No Bids",
    )

with metric2:
    st.metric(
        label="Current Leader",
        value=auction.highest_bidder if auction.highest_bidder else "None",
    )

with metric3:
    st.metric(
        label="Total Bids Recorded",
        value=str(len(auction.bids)),
    )

with metric4:
    st.metric(
        label="Total Blocks Mined",
        value=str(len(auction.blockchain.chain)),
    )

st.markdown("---")

# ─────────────────────────────────────────────────────────────
# Winner Celebration Banner (if ended)
# ─────────────────────────────────────────────────────────────
if auction.auction_ended:
    winner, win_amt = auction.get_winner()
    if winner:
        st.balloons()
        st.success(
            f"🎉 **AUCTION COMPLETED!** Winner: **{winner}** with the winning bid of **${win_amt:,.2f}** recorded permanently on Block #{len(auction.blockchain.chain)}!"
        )
    else:
        st.warning("⚠️ The auction has ended with no winning bids.")

# ─────────────────────────────────────────────────────────────
# Main Work Area: Bidding & Item Info (Left) | Live Ledger (Right)
# ─────────────────────────────────────────────────────────────
tab_auction, tab_ledger, tab_validator = st.tabs(
    ["🎯 Auction & Bidding", "⛓️ Blockchain Ledger Explorer", "🔍 Cryptographic Integrity Audit"]
)

with tab_auction:
    col_item, col_bid = st.columns([1, 1], gap="large")

    with col_item:
        st.subheader("📦 Auction Item Details")
        st.markdown(f"### {st.session_state.item_name}")
        st.write(st.session_state.item_description)

        if st.session_state.uploaded_image is not None:
            st.image(
                st.session_state.uploaded_image,
                caption=st.session_state.item_name,
                use_container_width=True,
            )
        else:
            # High quality digital artwork placeholder
            st.image(
                "https://images.unsplash.com/photo-1639762681485-074b7f938ba0?q=80&w=1000&auto=format&fit=crop",
                caption="Digital Asset Preview (Default placeholder)",
                use_container_width=True,
            )

    with col_bid:
        st.subheader("💰 Place a Verified Bid")

        if auction.auction_ended:
            st.info("🔒 Bidding is currently closed for this auction.")
        else:
            min_next_bid = (
                auction.current_highest_bid + 1.0
                if auction.current_highest_bid > 0
                else st.session_state.starting_bid
            )

            with st.form("bid_form", clear_on_submit=True):
                bidder_name = st.text_input(
                    "Bidder Full Name or Wallet Alias *",
                    placeholder="e.g. Alice Chen / 0x892a",
                )

                bid_amount = st.number_input(
                    f"Bid Amount ($) - Must exceed ${auction.current_highest_bid:,.2f}",
                    min_value=float(min_next_bid),
                    value=float(min_next_bid),
                    step=10.0,
                )

                submit_bid = st.form_submit_button(
                    "🚀 Mine Block & Submit Bid", use_container_width=True, type="primary"
                )

                if submit_bid:
                    if not bidder_name.strip():
                        st.error("Please enter a valid bidder name.")
                    elif bid_amount <= auction.current_highest_bid:
                        st.error(
                            f"Bid must be higher than current highest bid (${auction.current_highest_bid:,.2f})."
                        )
                    else:
                        success, message = auction.place_bid(bidder_name, bid_amount)
                        if success:
                            st.toast("✅ Bid verified and mined into the blockchain!", icon="⛓️")
                            st.rerun()
                        else:
                            st.error(message)

            st.write("**Quick Increment Presets:**")
            qcol1, qcol2, qcol3 = st.columns(3)
            with qcol1:
                if st.button("➕ Quick +$10", use_container_width=True):
                    val = max(auction.current_highest_bid + 10, st.session_state.starting_bid)
                    auction.place_bid("QuickBidder", val)
                    st.rerun()
            with qcol2:
                if st.button("➕ Quick +$50", use_container_width=True):
                    val = max(auction.current_highest_bid + 50, st.session_state.starting_bid)
                    auction.place_bid("QuickBidder", val)
                    st.rerun()
            with qcol3:
                if st.button("➕ Quick +$100", use_container_width=True):
                    val = max(auction.current_highest_bid + 100, st.session_state.starting_bid)
                    auction.place_bid("QuickBidder", val)
                    st.rerun()

        st.markdown("---")
        st.subheader("📜 Recent Bid Activity")
        if not auction.bids:
            st.caption("No bids recorded yet. Be the first bidder!")
        else:
            bid_rows = []
            for idx, b in enumerate(reversed(auction.bids), 1):
                bid_rows.append(
                    {
                        "Rank": f"#{len(auction.bids) - idx + 1}",
                        "Bidder": b["bidder"],
                        "Amount ($)": f"${b['amount']:,.2f}",
                    }
                )
            st.dataframe(bid_rows, use_container_width=True)

with tab_ledger:
    st.subheader("⛓️ Blockchain Ledger & Block Visualizer")
    st.write(
        "Inspect every cryptographic block in the chain from the **Genesis Block** to the latest bid transaction."
    )

    for i, block in enumerate(st.session_state.auction.blockchain.chain):
        is_genesis = block["index"] == 1
        block_time_str = datetime.datetime.fromtimestamp(
            block["timestamp"]
        ).strftime("%Y-%m-%d %H:%M:%S")

        st.markdown(
            f"""
            <div class="block-card">
                <div class="block-header">
                    <span class="block-title">{'📦 Block #1 (Genesis Block)' if is_genesis else f'📦 Block #{block["index"]}'}</span>
                    <span style="color: #64748b; font-size: 0.85rem;">🕒 Mined: {block_time_str}</span>
                </div>
                <div style="margin-bottom: 8px;">
                    <div class="hash-label">Current Hash (SHA-256):</div>
                    <div class="hash-badge">{block["hash"]}</div>
                </div>
                <div style="margin-bottom: 10px;">
                    <div class="hash-label">Previous Hash:</div>
                    <div class="hash-badge">{block["previous_hash"]}</div>
                </div>
                <div>
                    <div class="hash-label">Payload / Transactions ({len(block["transactions"])}):</div>
                    <pre style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px; font-size: 0.8rem; margin-top: 4px; overflow-x: auto;">{json.dumps(block["transactions"], indent=2) if block["transactions"] else "[Genesis State: Network Initialized with 0 transactions]"}</pre>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if i < len(st.session_state.auction.blockchain.chain) - 1:
            st.markdown('<div class="chain-link">⬇️ Cryptographic Hash Pointer ⬇️</div>', unsafe_allow_html=True)

with tab_validator:
    st.subheader("🔍 Cryptographic Verification & Tamper Detection")
    st.write(
        "Demonstrate blockchain immutability. Each block's hash depends on its contents and the previous block's hash. "
        "Any modification to a past bid immediately breaks the cryptographic chain."
    )

    valid = auction.blockchain.is_valid()
    if valid:
        st.success("✅ **Blockchain Status: 100% VALID.** All SHA-256 hashes and previous hash pointers match perfectly.")
    else:
        st.error("🚨 **Blockchain Status: TAMPER DETECTED!** A block's content or previous hash has been modified.")

    st.markdown("---")
    st.subheader("🧪 Live Academic Tamper Demonstration (For College Presentation)")
    st.caption("Use this feature during your presentation to prove to your professor how blockchain protects against fraudulent bids.")

    tamper_col1, tamper_col2 = st.columns(2)

    with tamper_col1:
        st.write("**Simulate Tampering**")
        if len(auction.blockchain.chain) > 1:
            block_options = [f"Block #{b['index']}" for b in auction.blockchain.chain if b['index'] > 1]
            selected_block_str = st.selectbox("Select Block to Tamper With", block_options)
            fake_amount = st.number_input("Change Bid Amount To ($)", value=999999.0, step=100.0)

            if st.button("😈 Tamper With Block Data", type="secondary"):
                blk_idx = int(selected_block_str.split("#")[1]) - 1
                if auction.blockchain.chain[blk_idx]["transactions"]:
                    auction.blockchain.chain[blk_idx]["transactions"][0]["amount"] = fake_amount
                    st.warning(f"Block #{blk_idx + 1} transaction amount altered to ${fake_amount:,.2f} without recalculating hash!")
                    st.rerun()
        else:
            st.info("Place at least one bid to test the tampering demonstration.")

    with tamper_col2:
        st.write("**Recalculate / Restore Chain**")
        if st.button("🛡️ Re-Mine / Fix Hashes (Restore Integrity)", type="primary"):
            # Recalculate valid hashes
            for idx, blk in enumerate(auction.blockchain.chain):
                if idx > 0:
                    blk["previous_hash"] = auction.blockchain.chain[idx - 1]["hash"]
                blk["hash"] = auction.blockchain.calculate_hash(blk)
            st.success("Chain restored and re-hashed.")
            st.rerun()
