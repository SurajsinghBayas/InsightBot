import sys
from sqlalchemy import create_engine, sql

def init_db():
    engine = create_engine("postgresql://postgres:password@localhost:5432/insight_db")
    with engine.connect() as conn:
        try:
            # Create dummy table
            conn.execute(sql.text("""
                CREATE TABLE IF NOT EXISTS public.sales_daily (
                    date date NOT NULL,
                    region text NOT NULL,
                    category text NOT NULL,
                    revenue numeric(12,2) NOT NULL,
                    orders integer NOT NULL,
                    created_at timestamptz NOT NULL DEFAULT now(),
                    PRIMARY KEY (date, region, category)
                );
            """))
            # Insert some data if empty
            result = conn.execute(sql.text("SELECT count(*) FROM sales_daily"))
            if result.scalar() == 0:
                conn.execute(sql.text("""
                    INSERT INTO public.sales_daily (date, region, category, revenue, orders) VALUES
                    ('2025-09-01', 'North', 'Electronics', 125000.50, 310),
                    ('2025-09-01', 'South', 'Grocery', 54000.00, 820),
                    ('2025-09-01', 'West', 'Fashion', 40500.00, 190),
                    ('2025-09-02', 'North', 'Electronics', 132500.00, 332),
                    ('2025-09-02', 'West', 'Fashion', 45500.00, 210),
                    ('2025-09-02', 'East', 'Grocery', 62000.00, 870);
                """))
                print("Dummy data seeded.")
            else:
                print("Table already has data.")
            conn.commit()
        except Exception as e:
            print(f"Error seeding DB: {e}", file=sys.stderr)

if __name__ == "__main__":
    init_db()
