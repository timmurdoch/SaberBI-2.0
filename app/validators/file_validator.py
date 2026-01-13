"""
File validation for secure uploads.
Includes file type checking, size limits, and CSV injection prevention.
"""
import re
import magic
from typing import Tuple, Optional, List
from pathlib import Path
from config.settings import settings


class FileValidator:
    """Validates uploaded files for security and content safety."""

    # Allowed MIME types
    ALLOWED_MIME_TYPES = {
        "text/csv": [".csv"],
        "text/plain": [".csv", ".txt"],
        "application/json": [".json", ".geojson"],
        "application/geo+json": [".geojson"],
        "application/x-dbase": [".shp", ".dbf"],
        "application/x-shapefile": [".shp"]
    }

    # Dangerous file extensions (blocked)
    DANGEROUS_EXTENSIONS = {
        ".exe", ".dll", ".so", ".dylib",  # Executables
        ".js", ".py", ".php", ".rb", ".sh", ".bat",  # Scripts
        ".zip", ".tar", ".gz", ".rar",  # Archives (except shapefile bundles)
    }

    # CSV injection patterns
    CSV_INJECTION_CHARS = ["=", "+", "-", "@", "\t", "\r"]

    def __init__(self):
        self.max_file_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024  # Convert to bytes
        self.max_rows = settings.MAX_DATASET_ROWS
        self.csv_injection_mode = settings.CSV_INJECTION_PREVENTION

    def validate_file_type(
        self,
        file_path: Path,
        expected_extension: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate file type using magic numbers (not just extension).

        Args:
            file_path: Path to uploaded file
            expected_extension: Expected file extension (e.g., '.csv')

        Returns:
            (is_valid, error_message) tuple
        """
        # Check file extension
        if not file_path.suffix.lower() == expected_extension.lower():
            return False, f"Invalid file extension. Expected {expected_extension}"

        # Check file exists and is readable
        if not file_path.exists() or not file_path.is_file():
            return False, "File not found or not readable"

        # Validate using magic numbers (file content)
        try:
            mime = magic.from_file(str(file_path), mime=True)

            # Check if MIME type is allowed
            if mime not in self.ALLOWED_MIME_TYPES:
                return False, f"Invalid file type detected: {mime}"

            # Check if extension matches MIME type
            allowed_extensions = self.ALLOWED_MIME_TYPES[mime]
            if expected_extension.lower() not in allowed_extensions:
                return False, f"File extension {expected_extension} does not match content type {mime}"

            return True, None

        except Exception as e:
            return False, f"File type validation error: {str(e)}"

    def validate_file_size(self, file_path: Path) -> Tuple[bool, Optional[str]]:
        """
        Validate file size is within limits.

        Args:
            file_path: Path to uploaded file

        Returns:
            (is_valid, error_message) tuple
        """
        file_size = file_path.stat().st_size

        if file_size > self.max_file_size:
            max_mb = self.max_file_size / (1024 * 1024)
            actual_mb = file_size / (1024 * 1024)
            return False, f"File size ({actual_mb:.2f}MB) exceeds maximum allowed ({max_mb}MB)"

        if file_size == 0:
            return False, "File is empty"

        return True, None

    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename to prevent path traversal and injection.

        Args:
            filename: Original filename

        Returns:
            Sanitized filename
        """
        # Remove path components (path traversal prevention)
        filename = Path(filename).name

        # Remove dangerous characters
        filename = re.sub(r'[^\w\s\-\.]', '', filename)

        # Remove leading/trailing whitespace and dots
        filename = filename.strip('. ')

        # Limit length
        if len(filename) > 255:
            # Keep extension, truncate name
            name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
            filename = name[:250] + ('.' + ext if ext else '')

        # Convert to lowercase
        filename = filename.lower()

        return filename

    def check_csv_injection(self, content: str, line_number: int = 0) -> Tuple[bool, Optional[str]]:
        """
        Check for CSV injection (formula injection) in cell content.

        Args:
            content: Cell content to check
            line_number: Line number for error reporting

        Returns:
            (is_safe, error_message) tuple
        """
        if not content or not isinstance(content, str):
            return True, None

        # Check for leading dangerous characters
        first_char = content[0] if content else ""

        if first_char in self.CSV_INJECTION_CHARS:
            if self.csv_injection_mode == "reject":
                return False, f"CSV injection detected at line {line_number}: Cell starts with '{first_char}'"
            elif self.csv_injection_mode == "strip":
                # Strip leading dangerous character
                return True, None  # Will be handled by caller
            elif self.csv_injection_mode == "prefix":
                # Add single quote prefix
                return True, None  # Will be handled by caller

        # Check for DDE and MSEXCEL patterns
        dangerous_patterns = [
            r'\|cmd',
            r'DDE\(',
            r'MSEXCEL\|',
        ]

        for pattern in dangerous_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                return False, f"Dangerous pattern detected at line {line_number}: {pattern}"

        return True, None

    def sanitize_csv_cell(self, content: str) -> str:
        """
        Sanitize CSV cell content based on configured mode.

        Args:
            content: Cell content

        Returns:
            Sanitized content
        """
        if not content or not isinstance(content, str):
            return content

        first_char = content[0] if content else ""

        if first_char in self.CSV_INJECTION_CHARS:
            if self.csv_injection_mode == "strip":
                # Strip leading dangerous character
                return content.lstrip("=+-@\t\r")
            elif self.csv_injection_mode == "prefix":
                # Add single quote prefix to neutralize
                return "'" + content

        return content

    def validate_csv_structure(
        self,
        file_path: Path
    ) -> Tuple[bool, Optional[str], Optional[int], Optional[int]]:
        """
        Validate CSV structure and count rows/columns.

        Args:
            file_path: Path to CSV file

        Returns:
            (is_valid, error_message, row_count, column_count) tuple
        """
        import csv

        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                # Try to detect delimiter
                sample = f.read(4096)
                f.seek(0)

                try:
                    dialect = csv.Sniffer().sniff(sample)
                except csv.Error:
                    dialect = csv.excel

                reader = csv.reader(f, dialect)

                # Read header
                try:
                    header = next(reader)
                    column_count = len(header)

                    if column_count == 0:
                        return False, "CSV file has no columns", 0, 0

                    if column_count > 100:
                        return False, f"Too many columns ({column_count}). Maximum is 100", 0, column_count

                except StopIteration:
                    return False, "CSV file is empty", 0, 0

                # Count rows
                row_count = 0
                for row in reader:
                    row_count += 1

                    # Check row limit
                    if row_count > self.max_rows:
                        return False, f"Too many rows ({row_count}). Maximum is {self.max_rows}", row_count, column_count

                if row_count == 0:
                    return False, "CSV file has no data rows", 0, column_count

                return True, None, row_count, column_count

        except UnicodeDecodeError:
            return False, "File encoding error. Please use UTF-8 encoding", 0, 0
        except Exception as e:
            return False, f"CSV validation error: {str(e)}", 0, 0


# Global validator instance
file_validator = FileValidator()
