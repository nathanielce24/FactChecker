"""Results display component for fact-checking results."""
from nicegui import ui
from typing import Dict, Any
from ui.styles import COLORS


class ResultsDisplay:
    """Component for displaying fact-checking results."""
    
    def __init__(self):
        """Initialize the results display."""
        self.results_container = None
        self.html_content = None
        
    def build(self) -> 'ResultsDisplay':
        """Build and return the results display component with modern design."""
        from ui.styles import COLORS, COMPONENTS, BORDER_RADIUS, SPACING
        
        card_style = COMPONENTS['card']
        with ui.card().classes('w-full').style(
            f'background-color: {card_style["bg"]}; '
            f'border: 1px solid {card_style["border"]}; '
            f'border-radius: {card_style["radius"]}; '
            f'box-shadow: {card_style["shadow"]};'
        ):
            with ui.column().classes('w-full gap-4').style(f'padding: {SPACING["xl"]}'):
                # Header with icon
                with ui.row().classes('items-center gap-3 mb-2'):
                    ui.icon('assignment', size='24px').style(f'color: {COLORS["accent"]}')
                    ui.label('Analysis Results').classes('text-xl font-semibold').style(
                        f'color: {COLORS["text_primary"]}'
                    )
                
                # Results container with modern styling
                self.html_content = ui.html(content='', sanitize=False)
                self.html_content.classes('w-full overflow-auto')
                self.html_content.style(
                    f'min-height: 300px; '
                    f'max-height: 700px; '
                    f'background-color: {COLORS["bg_primary"]}; '
                    f'border-radius: {BORDER_RADIUS["md"]}; '
                    f'padding: {SPACING["lg"]}; '
                    'font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; '
                    f'color: {COLORS["text_secondary"]}; '
                    'line-height: 1.6;'
                )
        
        return self
    
    def display_results(self, results: Dict[str, Any]) -> None:
        """
        Display fact-checking results.
        
        Args:
            results: Dictionary of claim -> verdict_data mappings
        """
        if not results:
            self.html_content.content = f'<p style="color: {COLORS["text_tertiary"]}; text-align: center; padding: 2rem;">No claims found to fact check.</p>'
            return
        
        html_parts = []
        
        for i, (claim, verdict_data) in enumerate(results.items(), 1):
            # Claim card with modern styling
            claim_html = f'''
            <div style="
                margin-bottom: 1.5rem;
                background: linear-gradient(135deg, {COLORS['bg_secondary']} 0%, rgba(30, 41, 59, 0.5) 100%);
                border: 1px solid {COLORS['border']};
                border-radius: 12px;
                padding: 1.5rem;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
            ">
                <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 1rem;">
                    <span style="
                        display: inline-block;
                        background: {COLORS['accent']};
                        color: white;
                        font-size: 0.75rem;
                        font-weight: 700;
                        padding: 0.25rem 0.75rem;
                        border-radius: 9999px;
                        letter-spacing: 0.05em;
                    ">CLAIM {i}</span>
                </div>
                <p style="
                    margin: 0 0 1.25rem 0;
                    font-size: 1rem;
                    font-weight: 500;
                    color: {COLORS['text_primary']};
                    line-height: 1.6;
                ">{claim}</p>
            '''
            
            # Verdict section with modern badge
            verdict = verdict_data.get('verdict', 'Unknown').upper()
            
            # Determine verdict styling
            if "TRUE" in verdict or "SUPPORTED" in verdict:
                verdict_color = COLORS['verdict_true']
                verdict_icon = '✓'
            elif "FALSE" in verdict or "REFUTED" in verdict:
                verdict_color = COLORS['verdict_false']
                verdict_icon = '✗'
            else:
                verdict_color = COLORS['verdict_uncertain']
                verdict_icon = '?'
            
            claim_html += f'''
                <div style="
                    margin: 0 0 1.25rem 0;
                    padding: 1rem;
                    background: rgba({hex_to_rgb(verdict_color)}, 0.1);
                    border-left: 4px solid {verdict_color};
                    border-radius: 8px;
                ">
                    <div style="display: flex; align-items: center; gap: 0.5rem;">
                        <span style="font-size: 1.25rem;">{verdict_icon}</span>
                        <span style="color: {verdict_color}; font-weight: 700; font-size: 0.9375rem; letter-spacing: 0.05em;">
                            {verdict}
                        </span>
                    </div>
                </div>
            '''
            
            # Summary with better typography
            summary = verdict_data.get('summary', 'No summary provided.')
            claim_html += f'''
                <div style="margin: 0 0 1rem 0;">
                    <h4 style="
                        margin: 0 0 0.5rem 0;
                        font-size: 0.875rem;
                        font-weight: 600;
                        color: {COLORS['text_secondary']};
                        text-transform: uppercase;
                        letter-spacing: 0.05em;
                    ">Summary</h4>
                    <p style="
                        margin: 0;
                        font-size: 0.9375rem;
                        color: {COLORS['text_secondary']};
                        line-height: 1.7;
                    ">{summary}</p>
                </div>
            '''
            
            # Queries with cleaner list styling
            queries = verdict_data.get('queries', [])
            if queries:
                claim_html += f'''
                    <div style="margin: 1rem 0;">
                        <h4 style="
                            margin: 0 0 0.5rem 0;
                            font-size: 0.875rem;
                            font-weight: 600;
                            color: {COLORS['text_secondary']};
                            text-transform: uppercase;
                            letter-spacing: 0.05em;
                        ">Search Queries</h4>
                        <ul style="
                            margin: 0;
                            padding-left: 1.25rem;
                            font-size: 0.875rem;
                            color: {COLORS['text_tertiary']};
                            line-height: 1.6;
                        ">
                '''
                for query in queries:
                    claim_html += f'<li style="margin: 0.375rem 0;">{query}</li>'
                claim_html += '</ul></div>'
            
            # Key sources with modern list
            key_sources = verdict_data.get('key_sources', [])
            if key_sources:
                claim_html += f'''
                    <div style="margin: 1rem 0;">
                        <h4 style="
                            margin: 0 0 0.5rem 0;
                            font-size: 0.875rem;
                            font-weight: 600;
                            color: {COLORS['text_secondary']};
                            text-transform: uppercase;
                            letter-spacing: 0.05em;
                        ">Key Sources</h4>
                        <ul style="
                            margin: 0;
                            padding-left: 1.25rem;
                            font-size: 0.875rem;
                            color: {COLORS['primary_light']};
                            line-height: 1.6;
                        ">
                '''
                for source in key_sources:
                    claim_html += f'<li style="margin: 0.375rem 0; word-break: break-all;">{source}</li>'
                claim_html += '</ul></div>'
            
            # Limitations with warning styling
            limitations = verdict_data.get('limitations', [])
            if limitations:
                claim_html += f'''
                    <div style="margin: 1rem 0;">
                        <h4 style="
                            margin: 0 0 0.5rem 0;
                            font-size: 0.875rem;
                            font-weight: 600;
                            color: {COLORS['verdict_uncertain']};
                            text-transform: uppercase;
                            letter-spacing: 0.05em;
                        ">⚠ Limitations</h4>
                        <ul style="
                            margin: 0;
                            padding-left: 1.25rem;
                            font-size: 0.875rem;
                            color: {COLORS['text_tertiary']};
                            line-height: 1.6;
                        ">
                '''
                for limitation in limitations:
                    claim_html += f'<li style="margin: 0.375rem 0;">{limitation}</li>'
                claim_html += '</ul></div>'
            
            claim_html += '</div>'
            
            html_parts.append(claim_html)
        
        self.html_content.content = ''.join(html_parts)
    
    def display_error(self, error_msg: str) -> None:
        """
        Display an error message with modern styling.
        
        Args:
            error_msg: Error message to display
        """
        html = f'''
        <div style="
            padding: 1.5rem;
            background: rgba(239, 68, 68, 0.1);
            border: 1px solid {COLORS['verdict_false']};
            border-left: 4px solid {COLORS['verdict_false']};
            border-radius: 8px;
        ">
            <div style="display: flex; align-items: center; gap: 0.75rem;">
                <span style="font-size: 1.5rem;">⚠</span>
                <div>
                    <h4 style="margin: 0 0 0.25rem 0; color: {COLORS['verdict_false']}; font-weight: 600; font-size: 0.875rem; text-transform: uppercase;">Error</h4>
                    <p style="margin: 0; color: {COLORS['text_secondary']}; font-size: 0.9375rem;">{error_msg}</p>
                </div>
            </div>
        </div>
        '''
        self.html_content.content = html
    
    def display_info(self, info_msg: str) -> None:
        """
        Display an info message with modern styling.
        
        Args:
            info_msg: Info message to display
        """
        html = f'''
        <div style="
            padding: 1.5rem;
            background: rgba(59, 130, 246, 0.1);
            border: 1px solid {COLORS['primary']};
            border-left: 4px solid {COLORS['primary']};
            border-radius: 8px;
            text-align: center;
        ">
            <div style="display: flex; align-items: center; justify-content: center; gap: 0.75rem;">
                <span style="font-size: 1.5rem;">ℹ</span>
                <p style="margin: 0; color: {COLORS['text_secondary']}; font-size: 0.9375rem;">{info_msg}</p>
            </div>
        </div>
        '''
        self.html_content.content = html
    
    def clear(self) -> None:
        """Clear the results display."""
        self.html_content.content = ''


def hex_to_rgb(hex_color: str) -> str:
    """
    Convert hex color to RGB string.
    
    Args:
        hex_color: Color in hex format (#RRGGBB)
    
    Returns:
        RGB string (R, G, B)
    """
    hex_color = hex_color.lstrip('#')
    return ','.join(str(int(hex_color[i:i+2], 16)) for i in (0, 2, 4))
