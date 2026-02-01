"""Visual HTML Diff - Shows changes inline with <ins> and <del> tags"""

from lxml import html, etree
from lxml.html import diff as htmldiff
from bs4 import BeautifulSoup


class VisualHTMLDiffer:
    """
    Creates visual diffs with inline change highlighting
    
    Uses <ins> tags for additions (green)
    Uses <del> tags for deletions (red strikethrough)
    """
    
    def __init__(self):
        self.style = """
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 20px auto;
                padding: 20px;
                background: #f5f5f5;
            }
            
            .diff-container {
                background: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
            
            .diff-header {
                background: #667eea;
                color: white;
                padding: 15px 20px;
                border-radius: 8px 8px 0 0;
                margin: -30px -30px 20px -30px;
            }
            
            .diff-header h1 {
                margin: 0;
                font-size: 1.5rem;
            }
            
            .diff-stats {
                background: #f8f9fa;
                padding: 15px;
                border-radius: 6px;
                margin-bottom: 20px;
                border-left: 4px solid #667eea;
            }
            
            .diff-content {
                line-height: 1.8;
            }
            
            /* Insertions (additions) */
            ins {
                background-color: #d4edda;
                color: #155724;
                text-decoration: none;
                padding: 2px 4px;
                border-radius: 3px;
                font-weight: 500;
            }
            
            /* Deletions (removals) */
            del {
                background-color: #f8d7da;
                color: #721c24;
                text-decoration: line-through;
                padding: 2px 4px;
                border-radius: 3px;
            }
            
            /* Changed sections */
            .diff-changed {
                background-color: #fff3cd;
                padding: 2px 4px;
                border-left: 3px solid #ffc107;
                margin: 5px 0;
                display: inline-block;
            }
            
            /* No changes */
            .no-changes {
                padding: 40px;
                text-align: center;
                color: #28a745;
                font-size: 1.2rem;
                background: #d4edda;
                border-radius: 6px;
            }
            
            /* Stats badges */
            .stat-badge {
                display: inline-block;
                padding: 5px 12px;
                margin: 5px;
                border-radius: 20px;
                font-weight: bold;
                font-size: 0.9rem;
            }
            
            .stat-added {
                background: #d4edda;
                color: #155724;
            }
            
            .stat-removed {
                background: #f8d7da;
                color: #721c24;
            }
        </style>
        """
    
    def create_visual_diff(self, old_html, new_html):
        """
        Create visual diff with inline change highlighting
        
        Args:
            old_html: Original HTML string
            new_html: New HTML string
        
        Returns:
            HTML string with <ins> and <del> tags showing changes
        """
        
        try:
            # Clean HTML first
            old_clean = self._prepare_html(old_html)
            new_clean = self._prepare_html(new_html)
            
            # Use lxml's built-in HTML diff
            diff_result = htmldiff.htmldiff(old_clean, new_clean)
            
            # Count changes
            stats = self._count_changes(diff_result)
            
            # Wrap in nice container
            final_html = self._create_final_output(diff_result, stats)
            
            return final_html
            
        except Exception as e:
            return self._create_error_output(str(e))
    
    def _prepare_html(self, html_string):
        """Clean and prepare HTML for diffing"""
        
        # Parse with BeautifulSoup first for cleaning
        soup = BeautifulSoup(html_string, 'html.parser')
        
        # Remove scripts and styles (noise)
        for tag in soup(['script', 'style', 'meta', 'link']):
            tag.decompose()
        
        # Get cleaned HTML
        cleaned = str(soup)
        
        return cleaned
    
    def _count_changes(self, diff_html):
        """Count insertions and deletions in diff result"""
        
        soup = BeautifulSoup(diff_html, 'html.parser')
        
        insertions = len(soup.find_all('ins'))
        deletions = len(soup.find_all('del'))
        
        return {
            'insertions': insertions,
            'deletions': deletions,
            'total': insertions + deletions
        }
    
    def _create_final_output(self, diff_html, stats):
        """Wrap diff in styled HTML container"""
        
        if stats['total'] == 0:
            content = '<div class="no-changes">✓ No changes detected!</div>'
        else:
            content = f'''
            <div class="diff-stats">
                <strong>Changes Detected:</strong>
                <span class="stat-badge stat-added">+{stats['insertions']} additions</span>
                <span class="stat-badge stat-removed">-{stats['deletions']} deletions</span>
            </div>
            <div class="diff-content">
                {diff_html}
            </div>
            '''
        
        final_html = f'''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>HTML Visual Diff</title>
            {self.style}
        </head>
        <body>
            <div class="diff-container">
                <div class="diff-header">
                    <h1>📊 HTML Visual Diff</h1>
                </div>
                {content}
            </div>
        </body>
        </html>
        '''
        
        return final_html
    
    def _create_error_output(self, error_message):
        """Create error page"""
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Diff Error</title>
            {self.style}
        </head>
        <body>
            <div class="diff-container">
                <div class="diff-header">
                    <h1>❌ Error Creating Diff</h1>
                </div>
                <div style="padding: 20px; background: #f8d7da; border-radius: 6px;">
                    <strong>Error:</strong> {error_message}
                </div>
            </div>
        </body>
        </html>
        '''


class HybridHTMLDiffer:
    """
    Combines both approaches:
    - Structural diff for API/technical details
    - Visual diff for human-readable changes
    """
    
    def __init__(self):
        from .diff_service import HTMLDiffer
        self.structural_differ = HTMLDiffer()
        self.visual_differ = VisualHTMLDiffer()
    
    def create_full_comparison(self, old_html, new_html):
        """
        Create comprehensive comparison with both diff types
        
        Returns:
            {
                'structural': {...},  # Detailed technical diff
                'visual_html': '...',  # Visual diff HTML
            }
        """
        
        # Get structural diff (for API)
        structural = self.structural_differ.compare(old_html, new_html)
        
        # Get visual diff (for humans)
        visual = self.visual_differ.create_visual_diff(old_html, new_html)
        
        return {
            'structural': structural,
            'visual_html': visual
        }