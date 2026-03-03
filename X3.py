#!/usr/bin/env python3
"""
Nmap to DOCX Report Converter
Converts raw Nmap scan output to formatted DOCX reports following IRI's standard template.
"""

import re
import argparse
import logging
import json
import yaml
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


class NmapToDocxConverter:
    """
    Converts Nmap scan results to DOCX reports with proper formatting and structure.
    """

    def __init__(self):
        """Initialize the converter with configuration and document setup."""
        self.document = Document()
        self.setup_logging()
        self.load_config()
        self.setup_styles()
        self.scan_counter = 0

    def setup_logging(self) -> None:
        """Configure logging system."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

    def load_config(self) -> None:
        """Load configuration from YAML files."""
        try:
            with open('/mnt/d/iri_scanner/iri_scanner/config/scan_types.yaml', 'r', encoding='utf-8') as f:
                self.scan_config = yaml.safe_load(f)
            
            with open('/mnt/d/iri_scanner/iri_scanner/config/document_styles.yaml', 'r', encoding='utf-8') as f:
                self.style_config = yaml.safe_load(f)
                
            self.logger.info("Configuration files loaded successfully")
        except Exception as e:
            self.logger.error(f"Failed to load configuration files: {e}")
            raise

    def setup_styles(self) -> None:
        """Setup custom styles matching the Word document format from configuration."""
        styles = self.document.styles

        # Custom Title style
        if 'Custom Title' not in [s.name for s in styles]:
            title_style = styles.add_style('Custom Title', WD_STYLE_TYPE.PARAGRAPH)
            title_font = title_style.font
            title_font.name = self.style_config['styles']['custom_title']['font']['name']
            title_font.size = Pt(self.style_config['styles']['custom_title']['font']['size'])
            title_font.bold = self.style_config['styles']['custom_title']['font']['bold']
            title_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title_style.paragraph_format.space_after = Pt(self.style_config['styles']['custom_title']['paragraph']['space_after'])

        # Custom Normal style
        if 'Custom Normal' not in [s.name for s in styles]:
            normal_style = styles.add_style('Custom Normal', WD_STYLE_TYPE.PARAGRAPH)
            normal_font = normal_style.font
            normal_font.name = self.style_config['styles']['custom_normal']['font']['name']
            normal_font.size = Pt(self.style_config['styles']['custom_normal']['font']['size'])
            normal_style.paragraph_format.space_after = Pt(self.style_config['styles']['custom_normal']['paragraph']['space_after'])

        # Nmap Output style for code blocks
        if 'Nmap Output' not in [s.name for s in styles]:
            nmap_style = styles.add_style('Nmap Output', WD_STYLE_TYPE.PARAGRAPH)
            nmap_font = nmap_style.font
            nmap_font.name = self.style_config['styles']['nmap_output']['font']['name']
            nmap_font.size = Pt(self.style_config['styles']['nmap_output']['font']['size'])
            nmap_style.paragraph_format.left_indent = Inches(self.style_config['styles']['nmap_output']['paragraph']['left_indent'])
            nmap_style.paragraph_format.line_spacing = self.style_config['styles']['nmap_output']['paragraph']['line_spacing']
            nmap_style.paragraph_format.space_after = Pt(self.style_config['styles']['nmap_output']['paragraph']['space_after'])

    def normalize_scan_type(self, scan_type: str) -> str:
        """
        Normalize scan type names from UPPERCASE to proper Title Case.
        
        Args:
            scan_type: Raw scan type string to normalize
            
        Returns:
            Normalized scan type name
        """
        upper_type = scan_type.upper().strip()
        
        for scan_config in self.scan_config['scan_types'].values():
            if 'normalization_patterns' in scan_config:
                if upper_type in scan_config['normalization_patterns']:
                    return scan_config['name']
        
        return scan_type.strip()

    def parse_nmap_output(self, content: str) -> Dict[str, str]:
        """
        Parse nmap output and organize by scan type.
        
        Args:
            content: Raw Nmap scan output
            
        Returns:
            Dictionary of scan sections organized by scan type
        """
        scan_sections = {}
        current_scan_type = None
        current_content = []

        for line in content.splitlines():
            # Look for scan type markers - format: "📌 1. SSL CIPHER ENUMERATION"
            if '📌' in line and '.' in line:
                if current_scan_type and current_content:
                    scan_sections[current_scan_type] = '\n'.join(current_content)
                
                # Extract scan type after the number and period
                parts = line.split('.', 1)
                if len(parts) > 1:
                    raw_scan_type = parts[1].strip()
                else:
                    raw_scan_type = line.strip()
                
                current_scan_type = self.normalize_scan_type(raw_scan_type)
                current_content = []
                continue

            if current_scan_type:
                current_content.append(line)

        # Add last section
        if current_scan_type and current_content:
            scan_sections[current_scan_type] = '\n'.join(current_content)

        # If no sections found, detect scan type from content
        if not scan_sections:
            scan_type = self.detect_scan_type(content)
            scan_sections[scan_type] = content

        return scan_sections

    def detect_scan_type(self, content: str) -> str:
        """
        Detect scan type from content.
        
        Args:
            content: Raw scan content to analyze
            
        Returns:
            Detected scan type name
        """
        content_lower = content.lower()

        for scan_config in self.scan_config['scan_types'].values():
            if 'detection_patterns' in scan_config:
                for pattern in scan_config['detection_patterns']:
                    if pattern in content_lower:
                        return scan_config['name']
        
        return self.scan_config['scan_types']['default']['name']

    def extract_host_sections(self, content: str) -> Dict[str, str]:
        """
        Extract individual host sections from scan output.
        
        Args:
            content: Raw scan content for a specific scan type
            
        Returns:
            Dictionary of host sections organized by IP address
        """
        host_sections = {}
        current_host = None
        current_content = []

        for line in content.splitlines():
            # Look for target markers
            m = re.search(r'\[ Target: ([\d\.]+) \]', line)
            if m:
                if current_host and current_content:
                    host_sections[current_host] = '\n'.join(current_content)
                current_host = m.group(1)
                current_content = [line]
                continue

            if current_host:
                current_content.append(line)

        # Add last section
        if current_host and current_content:
            host_sections[current_host] = '\n'.join(current_content)

        # If no hosts found, return whole content
        if not host_sections:
            host_sections['Unknown'] = content

        return host_sections

    def get_host_alias(self, ip: str) -> str:
        """
        Get host alias from IP address mapping.
        
        Args:
            ip: IP address to look up
            
        Returns:
            Host alias or default if not found
        """
        try:
            with open('/mnt/d/iri_scanner/iri_scanner/host_aliases.json', 'r', encoding='utf-8') as f:
                mapping = json.load(f)
            return mapping.get(ip, 'Unknown-Host')
        except (FileNotFoundError, json.JSONDecodeError):
            self.logger.warning(f"Failed to load host aliases. Using default for IP: {ip}")
            # Fallback to hardcoded values if config file fails
            default_mapping = {
                '3.135.76.30': 'Prod-Audit',
                '3.18.34.103': 'Iriprod.ckn8gxulr9wz.us-east-2.rds.amazonaws.com (Prod_DB)',
                '18.221.192.236': 'UAT-Audit',
                '3.143.53.60': 'Iridev.ckn8gxulr9wz.us-east-2.rds.amazonaws.com (Dev_DB)',
                '3.138.164.20': 'Audit-Training',
                '18.218.143.25': 'UAT-SMTP',
                '3.143.178.28': 'UAT-SSO',
            }
            return default_mapping.get(ip, 'Unknown-Host')

    def determine_scan_presence(self, content: str) -> str:
        """
        Determine if scan found vulnerabilities.
        
        Args:
            content: Scan content to analyze
            
        Returns:
            Presence status: 'Positive', 'Negative', or 'Mixed'
        """
        lower = content.lower()
        
        # Count positive indicators
        positive = sum(1 for term in self.scan_config['vulnerability_detection']['positive_indicators'] 
                      if term in lower)
        
        # Count negative indicators
        negative = sum(1 for term in self.scan_config['vulnerability_detection']['negative_indicators']
                      if term in lower)

        if positive > negative:
            return 'Positive'
        elif negative > positive:
            return 'Negative'
        else:
            return 'Mixed'

    def create_report_header(self) -> None:
        """Create report header with title and metadata."""
        # Title
        title = self.document.add_paragraph(self.scan_config['report_structure']['title'], style='Custom Title')
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Organization
        org = self.document.add_paragraph(self.scan_config['report_structure']['organization'], style='Custom Title')
        org.alignment = WD_ALIGN_PARAGRAPH.CENTER
        org_run = org.runs[0]
        org_run.font.size = Pt(14)
        
        self.document.add_paragraph()
        
        # Release Date
        date_para = self.document.add_paragraph(style='Custom Normal')
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_run = date_para.add_run(f'Release Date: {datetime.now().strftime("%dth %B %Y")}')
        date_run.font.size = Pt(11)
        
        self.document.add_paragraph()
        
        # Confidentiality Notice (in a table/box)
        table = self.document.add_table(rows=1, cols=1)
        table.style = self.style_config['tables']['default']['style']
        cell = table.cell(0, 0)
        cell_para = cell.paragraphs[0]
        
        cell_para.text = self.scan_config['report_structure']['confidentiality_notice']
        cell_para.style = 'Custom Normal'
        
        self.document.add_page_break()

    def insert_builtin_toc(self) -> None:
        """Insert a built-in Table of Contents."""
        toc_heading = self.document.add_paragraph('Table of Contents', style='Heading 1')
        
        # Insert TOC field
        p = self.document.add_paragraph()
        fld = OxmlElement('w:fldSimple')
        fld.set(qn('w:instr'), 'TOC \\o "1-2" \\h \\z \\u')
        p._p.append(fld)
        
        self.document.add_page_break()

    def add_scan_description(self, scan_type: str) -> None:
        """
        Add description for each scan type.
        
        Args:
            scan_type: Scan type name to get description for
        """
        for scan_config in self.scan_config['scan_types'].values():
            if scan_config['name'] == scan_type and 'description' in scan_config:
                para = self.document.add_paragraph(scan_config['description'], style='Custom Normal')
                self.document.add_paragraph()
                return
        
        self.logger.warning(f"No description found for scan type: '{scan_type}'")

    def add_scan_section(self, scan_type: str, content: str) -> None:
        """
        Add a scan section with all host results.
        
        Args:
            scan_type: Type of scan
            content: Raw scan content
        """
        self.scan_counter += 1
        
        # Main heading
        main_heading = f'{self.scan_counter}. {scan_type}'
        self.document.add_paragraph(main_heading, style='Heading 1')
        
        # Add description if available
        self.add_scan_description(scan_type)
        
        # Determine presence
        presence = self.determine_scan_presence(content)
        
        # Create presence table
        table = self.document.add_table(rows=1, cols=1)
        table.style = self.style_config['tables']['default']['style']
        cell = table.cell(0, 0)
        cell_para = cell.paragraphs[0]
        cell_para.text = f'Presence: {presence}'
        cell_para.style = 'Custom Normal'
        cell_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cell_para.runs[0]
        run.bold = True
        
        self.document.add_paragraph()
        
        # Extract and add host sections
        hosts = self.extract_host_sections(content)
        
        for idx, (ip, host_content) in enumerate(hosts.items(), start=1):
            alias = self.get_host_alias(ip)
            
            # Host heading
            if ip != 'Unknown':
                text = f'{self.scan_counter}.{idx} Host: {ip} ({alias})'
            else:
                text = f'{self.scan_counter}.{idx} Scan Results'
            
            self.document.add_paragraph(text, style='Heading 2')
            
            # Host content table
            table = self.document.add_table(rows=1, cols=1)
            table.style = self.style_config['tables']['default']['style']
            table.autofit = self.style_config['tables']['default']['autofit']
            table.columns[0].width = Inches(6.0)
            
            cell = table.cell(0, 0)
            cell_para = cell.paragraphs[0]
            cell_para.clear()
            
            # Add content lines
            for line in host_content.splitlines():
                if line.strip():
                    p = cell.add_paragraph(style='Nmap Output')
                    p.text = line
            
            self.document.add_paragraph()
        
        self.document.add_page_break()

    def create_classification_table(self) -> None:
        """Create vulnerability classification summary table."""
        self.document.add_paragraph('Classification of Vulnerability Findings', style='Heading 1')
        
        # Create table with headers
        table = self.document.add_table(rows=1, cols=6)
        table.style = self.style_config['tables']['default']['style']
        
        # Header row
        headers = self.scan_config['classification_table']['headers']
        header_cells = table.rows[0].cells
        for idx, header in enumerate(headers):
            cell_para = header_cells[idx].paragraphs[0]
            cell_para.text = header
            cell_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = cell_para.runs[0]
            run.bold = True
        
        # Add data rows
        vulnerabilities = self.scan_config['classification_table']['vulnerabilities']
        environments = self.scan_config['classification_table']['environments']
        
        for env, ips in environments.items():
            for ip in ips:
                for vuln in vulnerabilities:
                    row = table.add_row()
                    row.cells[0].text = env
                    row.cells[1].text = ip
                    row.cells[2].text = vuln['name']
                    row.cells[3].text = vuln['priority']
                    row.cells[4].text = vuln['status']
                    row.cells[5].text = vuln['comment']

    def convert_to_docx(self, infile: str, outfile: str) -> None:
        """
        Main conversion function.
        
        Args:
            infile: Input file containing raw Nmap output
            outfile: Output file path for the DOCX report
            
        Raises:
            FileNotFoundError: If input file is not found
            Exception: If any other error occurs during conversion
        """
        try:
            with open(infile, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            scan_sections = self.parse_nmap_output(content)

            # 1) Header with confidentiality notice
            self.create_report_header()

            # 2) Table of Contents
            self.insert_builtin_toc()

            # 3) Scan sections
            for scan_type, sec in scan_sections.items():
                self.add_scan_section(scan_type, sec)

            # 4) Classification table
            self.create_classification_table()

            self.document.save(outfile)
            self.logger.info(f"Report saved successfully: {outfile}")

        except FileNotFoundError:
            self.logger.error(f"Input file not found: {infile}")
            raise
        except Exception as e:
            self.logger.error(f"Conversion error: {e}")
            raise


def main() -> None:
    """Main entry point for CLI usage."""
    parser = argparse.ArgumentParser(
        description='Convert Nmap results to DOCX report matching IRI format'
    )

    parser.add_argument('input_file', help='Nmap output text file')
    parser.add_argument(
        '-o', '--output',
        default='penetration_test_report.docx',
        help='Output DOCX file (default: penetration_test_report.docx)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable debug logging'
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    conv = NmapToDocxConverter()
    conv.convert_to_docx(args.input_file, args.output)

    print("✅ Conversion completed")
    print(f"📄 Saved to: {args.output}")


if __name__ == '__main__':
    main()