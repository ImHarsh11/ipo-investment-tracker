# Architecture

The repository is a deliberately separated monorepo. Next.js only presents API data; FastAPI owns validation, persistence, seeding, and every financial aggregate. PostgreSQL is configured through `DATABASE_URL`; tests use isolated SQLite databases.

## Domain choices

Monetary data is stored as `NUMERIC` and calculated with Python `Decimal`, never floating point. Lifecycle values are Python enums persisted by SQLAlchemy and exposed through Pydantic schemas. The initial schema includes IPOs, registrars, accounts, applications, allotments, holdings, sales, and transaction charges, with conservative nullable fields for information that is unknown at IPO launch.

## Extension points

`IPODataProvider` is a protocol-only abstraction. No scraper or third-party automation is shipped in Milestone 1. Future providers must identify their source, operate lawfully, and preserve manual entry as a fallback.

## Security

No broker password, PIN, OTP, PAN, or other unnecessary credential is modeled. API inputs are validated with Pydantic and persistence uses SQLAlchemy parameterized statements.

