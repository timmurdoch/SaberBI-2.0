"""
SQL query validation to prevent SQL injection and unauthorized access.
"""
import re
import sqlparse
from typing import Tuple, List, Optional
from config.settings import settings


class QueryValidator:
    """Validates SQL queries for security and complexity."""

    # Allowed SQL keywords (whitelist approach)
    ALLOWED_KEYWORDS = {
        "SELECT", "FROM", "WHERE", "JOIN", "INNER", "LEFT", "RIGHT",
        "ON", "AND", "OR", "GROUP", "BY", "ORDER", "LIMIT", "OFFSET",
        "AS", "DISTINCT", "COUNT", "SUM", "AVG", "MIN", "MAX",
        "LIKE", "IN", "BETWEEN", "IS", "NULL", "NOT", "ASC", "DESC"
    }

    # Blocked keywords (dangerous operations)
    BLOCKED_KEYWORDS = {
        "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
        "GRANT", "REVOKE", "TRUNCATE", "EXEC", "EXECUTE",
        "MERGE", "CALL", "EXPLAIN", "DESCRIBE", "SHOW",
        "SET", "DECLARE", "BEGIN", "COMMIT", "ROLLBACK"
    }

    # System tables that should never be accessible
    SYSTEM_TABLES = {
        "pg_", "information_schema", "pg_catalog",
        "users", "password_history", "revoked_tokens"
    }

    def __init__(self):
        self.max_length = 10000  # Maximum query length
        self.max_joins = settings.MAX_JOINS_PER_QUERY
        self.timeout_seconds = settings.MAX_QUERY_TIMEOUT_SECONDS

    def validate(
        self,
        query: str,
        allowed_tables: Optional[List[str]] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate SQL query for security and complexity.

        Args:
            query: SQL query string
            allowed_tables: List of allowed table names (whitelist)

        Returns:
            (is_valid, error_message) tuple
        """
        # Check query length
        if len(query) > self.max_length:
            return False, f"Query exceeds maximum length of {self.max_length} characters"

        # Remove comments to prevent comment-based injection
        query_no_comments = self._remove_comments(query)

        # Check for multiple statements (prevents SQL injection)
        if self._has_multiple_statements(query_no_comments):
            return False, "Multiple statements not allowed"

        # Parse query
        try:
            parsed = sqlparse.parse(query_no_comments)
            if not parsed:
                return False, "Invalid SQL syntax"

            statement = parsed[0]
        except Exception as e:
            return False, f"SQL parsing error: {str(e)}"

        # Check statement type (only SELECT allowed)
        if not self._is_select_statement(statement):
            return False, "Only SELECT statements are allowed"

        # Extract and validate tokens
        tokens = [token for token in statement.flatten() if not token.is_whitespace]

        # Check for blocked keywords
        blocked = self._check_blocked_keywords(tokens)
        if blocked:
            return False, f"Blocked keyword detected: {blocked}"

        # Validate table names
        tables = self._extract_table_names(statement)
        if allowed_tables:
            invalid_tables = self._validate_table_access(tables, allowed_tables)
            if invalid_tables:
                return False, f"Access denied to tables: {', '.join(invalid_tables)}"

        # Check for system table access
        system_tables = self._check_system_tables(tables)
        if system_tables:
            return False, f"Access denied to system tables: {', '.join(system_tables)}"

        # Check query complexity
        join_count = self._count_joins(statement)
        if join_count > self.max_joins:
            return False, f"Too many JOINs ({join_count}). Maximum allowed: {self.max_joins}"

        return True, None

    def _remove_comments(self, query: str) -> str:
        """Remove SQL comments to prevent comment-based injection."""
        # Remove single-line comments (-- comment)
        query = re.sub(r'--[^\n]*', '', query)

        # Remove multi-line comments (/* comment */)
        query = re.sub(r'/\*.*?\*/', '', query, flags=re.DOTALL)

        return query

    def _has_multiple_statements(self, query: str) -> bool:
        """Check if query contains multiple statements (SQL injection vector)."""
        # Simple check for semicolons (not perfect but catches most cases)
        statements = sqlparse.split(query)
        return len([s for s in statements if s.strip()]) > 1

    def _is_select_statement(self, statement) -> bool:
        """Check if statement is a SELECT query."""
        first_token = statement.token_first(skip_ws=True, skip_cm=True)
        return first_token and first_token.ttype is sqlparse.tokens.Keyword.DML and first_token.value.upper() == 'SELECT'

    def _check_blocked_keywords(self, tokens) -> Optional[str]:
        """Check for blocked keywords in query."""
        for token in tokens:
            if token.ttype in sqlparse.tokens.Keyword:
                keyword = token.value.upper()
                if keyword in self.BLOCKED_KEYWORDS:
                    return keyword
        return None

    def _extract_table_names(self, statement) -> List[str]:
        """Extract table names from SQL statement."""
        tables = []

        # Simple extraction from FROM and JOIN clauses
        from_seen = False
        join_seen = False

        for token in statement.tokens:
            if token.ttype is sqlparse.tokens.Keyword and token.value.upper() == 'FROM':
                from_seen = True
                continue

            if token.ttype is sqlparse.tokens.Keyword and 'JOIN' in token.value.upper():
                join_seen = True
                continue

            if from_seen or join_seen:
                if isinstance(token, sqlparse.sql.Identifier):
                    tables.append(token.get_real_name())
                    from_seen = False
                    join_seen = False
                elif isinstance(token, sqlparse.sql.IdentifierList):
                    for identifier in token.get_identifiers():
                        tables.append(identifier.get_real_name())
                    from_seen = False

        return tables

    def _validate_table_access(
        self,
        requested_tables: List[str],
        allowed_tables: List[str]
    ) -> List[str]:
        """Check if requested tables are in allowed list."""
        invalid = []
        for table in requested_tables:
            if table and table not in allowed_tables:
                invalid.append(table)
        return invalid

    def _check_system_tables(self, tables: List[str]) -> List[str]:
        """Check if query accesses system tables."""
        system_access = []
        for table in tables:
            if table:
                for system_prefix in self.SYSTEM_TABLES:
                    if table.lower().startswith(system_prefix):
                        system_access.append(table)
                        break
        return system_access

    def _count_joins(self, statement) -> int:
        """Count number of JOIN operations in query."""
        join_count = 0
        for token in statement.tokens:
            if token.ttype is sqlparse.tokens.Keyword and 'JOIN' in token.value.upper():
                join_count += 1
        return join_count


# Global validator instance
query_validator = QueryValidator()
