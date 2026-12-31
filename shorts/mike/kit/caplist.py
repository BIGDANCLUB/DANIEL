"""List every caption block: start, seconds, size, rows. Run inside an episode folder."""
import sys, os
sys.path.insert(0, os.getcwd())
import overlay, cap
print("  ".join(f"{a:.1f}|{b-a:.2f}|{int(px)}| " + " / ".join(" ".join(w for w, _ in r) for r in rows) + "\n" for a, b, px, rows in cap.C.blocks))
