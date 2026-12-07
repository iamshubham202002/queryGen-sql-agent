import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "demo.db"

conn = sqlite3.connect(DB_PATH)
conn.executescript("""
DROP TABLE IF EXISTS invoices;

CREATE TABLE invoices (
    invoice_id TEXT PRIMARY KEY,
    vendor TEXT NOT NULL,
    amount REAL NOT NULL,
    approval_status TEXT NOT NULL,
    purchase_order TEXT,
    invoice_date TEXT NOT NULL
);

INSERT INTO invoices VALUES
('INV-1001', 'Northwind Supplies', 420.00, 'Approved', 'PO-501', '2026-01-05'),
('INV-1002', 'Northwind Supplies', 420.00, 'Approved', 'PO-501', '2026-01-05'),
('INV-1003', 'City Office Goods', 9800.00, 'Pending', NULL, '2026-01-08'),
('INV-1004', 'Apex IT Services', 2400.00, 'Approved', 'PO-507', '2026-01-11'),
('INV-1005', 'Apex IT Services', 2100.00, 'Approved', 'PO-508', '2026-01-12'),
('INV-1006', 'Northwind Supplies', 6100.00, 'Pending', NULL, '2026-02-02'),
('INV-1007', 'City Office Goods', 1200.00, 'Approved', 'PO-510', '2026-02-06'),
('INV-1008', 'Blue Peak Consulting', 15000.00, 'Rejected', 'PO-512', '2026-02-15'),
('INV-1009', 'Apex IT Services', 980.00, 'Approved', 'PO-515', '2026-03-01'),
('INV-1010', 'Blue Peak Consulting', 5200.00, 'Approved', 'PO-517', '2026-03-08');
""")
conn.commit()
conn.close()

print(f"Created demo database at {DB_PATH}")
