#!/usr/bin/env python3
"""
Test module for report generation system.
"""

import unittest
import os
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
from X3 import NmapToDocxConverter


class TestNmapToDocxConverter(unittest.TestCase):
    """
    Unit tests for NmapToDocxConverter class.
    """

    def setUp(self):
        """Set up test environment."""
        self.converter = NmapToDocxConverter()
        self.test_dir = tempfile.mkdtemp()
        
        # Create test input file
        self.test_input = Path(self.test_dir) / "test_scan.txt"
        self.test_output = Path(self.test_dir) / "test_report.docx"
        
        # Sample scan content
        self.sample_content = """📌 1. SSL CIPHER ENUMERATION
[ Target: 3.135.76.30 ]
PORT    STATE SERVICE
443/tcp open  https
| ssl-enum-ciphers:
|   TLSv1.2:
|     ciphers:
|       TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256 (secp256r1) - A
|       TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384 (secp256r1) - A
|       TLS_RSA_WITH_AES_128_GCM_SHA256 (rsa 2048) - A
|       TLS_RSA_WITH_AES_256_GCM_SHA384 (rsa 2048) - A
|     compressors:
|       NULL
|_  least strength: A

📌 2. BRUTE FORCE TEST
[ Target: 3.135.76.30 ]
PORT    STATE  SERVICE
22/tcp  closed ssh
23/tcp  closed telnet
80/tcp  open   http
443/tcp open   https

📌 3. VULNERABILITY & EXPLOIT SCAN
[ Target: 3.135.76.30 ]
PORT    STATE  SERVICE
443/tcp open   https
| vuln: 
|   CVE-2021-34527: 
|     title: Microsoft Print Spooler Remote Code Execution Vulnerability
|     state: VULNERABLE
"""

        with open(self.test_input, 'w', encoding='utf-8') as f:
            f.write(self.sample_content)

    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)

    def test_initialization(self):
        """Test converter initialization."""
        self.assertIsInstance(self.converter, NmapToDocxConverter)
        self.assertIsNotNone(self.converter.document)

    def test_normalize_scan_type(self):
        """Test scan type normalization."""
        test_cases = [
            ("SSL CIPHER ENUMERATION", "SSL Cipher Enumeration"),
            ("BRUTE FORCE TEST", "Brute Force Test"),
            ("DOS VULNERABILITY SCAN", "DoS Vulnerability Scan"),
            ("VULNERABILITY & EXPLOIT SCAN", "Vulnerability & Exploit Scan"),
            ("HTTP SLOWLORIS CHECK", "HTTP Slowloris Check"),
            ("AGGRESSIVE SCAN", "Aggressive Scan"),
            ("Unknown Scan", "Unknown Scan")
        ]
        
        for input_type, expected in test_cases:
            self.assertEqual(self.converter.normalize_scan_type(input_type), expected)

    def test_parse_nmap_output(self):
        """Test parsing of Nmap output."""
        with open(self.test_input, 'r', encoding='utf-8') as f:
            content = f.read()
        
        sections = self.converter.parse_nmap_output(content)
        
        self.assertEqual(len(sections), 3)
        self.assertIn("SSL Cipher Enumeration", sections)
        self.assertIn("Brute Force Test", sections)
        self.assertIn("Vulnerability & Exploit Scan", sections)

    def test_detect_scan_type(self):
        """Test scan type detection from content."""
        # Test SSL scan detection
        ssl_content = "ssl-enum-ciphers"
        self.assertEqual(self.converter.detect_scan_type(ssl_content), "SSL Cipher Enumeration")
        
        # Test brute force detection
        brute_content = "http-brute"
        self.assertEqual(self.converter.detect_scan_type(brute_content), "Brute Force Test")
        
        # Test vulnerability scan detection
        vuln_content = "CVE-2021-1234"
        self.assertEqual(self.converter.detect_scan_type(vuln_content), "Vulnerability & Exploit Scan")
        
        # Test default detection
        default_content = "nmap scan results"
        self.assertEqual(self.converter.detect_scan_type(default_content), "Network Scan")

    def test_extract_host_sections(self):
        """Test host section extraction."""
        with open(self.test_input, 'r', encoding='utf-8') as f:
            content = f.read()
        
        sections = self.converter.parse_nmap_output(content)
        ssl_section = sections["SSL Cipher Enumeration"]
        hosts = self.converter.extract_host_sections(ssl_section)
        
        self.assertEqual(len(hosts), 1)
        self.assertIn("3.135.76.30", hosts)

    def test_determine_scan_presence_positive(self):
        """Test presence detection for positive findings."""
        positive_content = "vulnerable to CVE-2021-1234"
        self.assertEqual(self.converter.determine_scan_presence(positive_content), "Positive")

    def test_determine_scan_presence_negative(self):
        """Test presence detection for negative findings."""
        negative_content = "not vulnerable"
        self.assertEqual(self.converter.determine_scan_presence(negative_content), "Negative")

    def test_determine_scan_presence_mixed(self):
        """Test presence detection for mixed findings."""
        mixed_content = "vulnerable to some issues, not vulnerable to others"
        self.assertEqual(self.converter.determine_scan_presence(mixed_content), "Mixed")

    def test_get_host_alias(self):
        """Test host alias lookup."""
        known_ip = "3.135.76.30"
        alias = self.converter.get_host_alias(known_ip)
        self.assertEqual(alias, "Prod-Audit")

    def test_get_host_alias_unknown(self):
        """Test host alias lookup for unknown IP."""
        unknown_ip = "192.168.1.1"
        alias = self.converter.get_host_alias(unknown_ip)
        self.assertEqual(alias, "Unknown-Host")

    def test_conversion_process(self):
        """Test complete conversion process."""
        # Test that conversion completes without errors
        try:
            self.converter.convert_to_docx(str(self.test_input), str(self.test_output))
            self.assertTrue(os.path.exists(self.test_output))
            self.assertGreater(os.path.getsize(self.test_output), 0)
        except Exception as e:
            self.fail(f"Conversion failed: {e}")

    def test_invalid_file_handling(self):
        """Test handling of invalid input files."""
        invalid_input = Path(self.test_dir) / "nonexistent_file.txt"
        with self.assertRaises(FileNotFoundError):
            self.converter.convert_to_docx(str(invalid_input), str(self.test_output))


class TestConfigurationLoading(unittest.TestCase):
    """
    Tests for configuration loading.
    """

    def test_config_load(self):
        """Test that configuration files are properly loaded."""
        converter = NmapToDocxConverter()
        
        self.assertIsNotNone(converter.scan_config)
        self.assertIn("scan_types", converter.scan_config)
        self.assertIn("vulnerability_detection", converter.scan_config)
        self.assertIn("report_structure", converter.scan_config)
        
        self.assertIsNotNone(converter.style_config)
        self.assertIn("styles", converter.style_config)
        self.assertIn("tables", converter.style_config)

    def test_scan_types_config(self):
        """Test scan types configuration."""
        converter = NmapToDocxConverter()
        
        scan_types = converter.scan_config["scan_types"]
        self.assertIsInstance(scan_types, dict)
        self.assertGreater(len(scan_types), 0)
        
        # Check required fields for each scan type
        for scan_key, scan_config in scan_types.items():
            self.assertIn("name", scan_config)
            self.assertIn("description", scan_config)
            self.assertIsInstance(scan_config["detection_patterns"], list)
            self.assertIsInstance(scan_config["normalization_patterns"], list)

    def test_vulnerability_detection_config(self):
        """Test vulnerability detection configuration."""
        converter = NmapToDocxConverter()
        
        detection_config = converter.scan_config["vulnerability_detection"]
        self.assertIsNotNone(detection_config)
        self.assertIsInstance(detection_config["positive_indicators"], list)
        self.assertIsInstance(detection_config["negative_indicators"], list)
        self.assertGreater(len(detection_config["positive_indicators"]), 0)
        self.assertGreater(len(detection_config["negative_indicators"]), 0)


if __name__ == '__main__':
    unittest.main()