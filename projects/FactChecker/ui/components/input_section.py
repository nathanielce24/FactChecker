"""Input section component for the fact checker UI."""
from nicegui import ui
from typing import Callable, Optional


class InputSection:
    """Component for text input and control buttons."""
    
    def __init__(self, on_check_facts: Callable, on_clear_all: Callable):
        """
        Initialize the input section.
        
        Args:
            on_check_facts: Callback function when check facts is clicked
            on_clear_all: Callback function when clear all is clicked
        """
        self.on_check_facts = on_check_facts
        self.on_clear_all = on_clear_all
        self.check_button = None
        self.input_text_area = None
        self.pipeline_selector = None
        self._selected_pipeline = 'gemini'  # Default pipeline
        
    def build(self) -> ui.element:
        """Build and return the input section container with modern design."""
        from ui.styles import COLORS, COMPONENTS, BORDER_RADIUS, SPACING
        
        card_style = COMPONENTS['card']
        with ui.card().classes('w-full').style(
            f'background-color: {card_style["bg"]}; '
            f'border: 1px solid {card_style["border"]}; '
            f'border-radius: {card_style["radius"]}; '
            f'box-shadow: {card_style["shadow"]};'
        ):
            with ui.column().classes('w-full gap-6').style(f'padding: {SPACING["xl"]}'):
                # Title with icon
                with ui.row().classes('items-center gap-3'):
                    ui.icon('edit_note', size='24px').style(f'color: {COLORS["accent"]}')
                    ui.label('Input Text').classes('text-xl font-semibold').style(
                        f'color: {COLORS["text_primary"]}'
                    )
                
                # Text area with modern styling
                self.input_text_area = ui.textarea(
                    placeholder='Paste or type the text you want to fact-check...',
                    on_change=lambda: None
                ).classes('w-full font-sans')
                
                input_comp = COMPONENTS['input']
                self.input_text_area.style(
                    f'min-height: 180px; '
                    f'background-color: {input_comp["bg"]}; '
                    f'border: 2px solid {input_comp["border"]}; '
                    f'border-radius: {BORDER_RADIUS["md"]}; '
                    f'padding: {SPACING["md"]}; '
                    f'color: {input_comp["text"]}; '
                    f'font-size: 0.9375rem; '
                    'line-height: 1.6; '
                    'transition: border-color 0.2s ease;'
                )
                
                # Pipeline selector row
                with ui.row().classes('w-full items-center gap-3 mt-2'):
                    ui.icon('settings', size='20px').style(f'color: {COLORS["text_tertiary"]}')
                    ui.label('Pipeline:').style(f'color: {COLORS["text_secondary"]}; font-size: 0.875rem;')
                    
                    self.pipeline_selector = ui.select(
                        options={
                            'gemini': 'Gemini (Full NLP)',
                            'minicheck': 'MiniCheck (Efficient)'
                        },
                        value='gemini',
                        on_change=lambda e: self._handle_pipeline_change(e.value)
                    ).style(
                        f'min-width: 200px; '
                        f'background-color: {input_comp["bg"]}; '
                        f'color: {input_comp["text"]};'
                    ).props('dense outlined')
                    
                    # Info tooltip
                    with ui.element('div').style('margin-left: auto;'):
                        with ui.button(icon='info', on_click=lambda: None).props('flat dense round').style(
                            f'color: {COLORS["text_tertiary"]};'
                        ):
                            with ui.tooltip().style(
                                f'background-color: {COLORS["bg_tertiary"]}; '
                                f'color: {COLORS["text_primary"]}; '
                                'max-width: 300px; padding: 12px;'
                            ):
                                ui.markdown('''
**Gemini Pipeline**: Uses Google Gemini for all tasks including detailed source analysis with quote extraction.

**MiniCheck Pipeline**: Uses MiniCheck model for efficient source analysis (faster, lower cost). Uses 90% similarity threshold for dataset matching.
''')
                
                # Button row with modern styling
                with ui.row().classes('w-full gap-3 justify-end mt-2'):
                    ui.button(
                        'Clear',
                        on_click=self._handle_clear_all,
                        icon='clear'
                    ).props('flat').style(
                        f'color: {COLORS["text_tertiary"]}; '
                        'font-weight: 500; '
                        'text-transform: none; '
                        f'padding: {SPACING["sm"]} {SPACING["md"]};'
                    )
                    
                    self.check_button = ui.button(
                        'Check Facts',
                        on_click=self._handle_check_facts,
                        icon='fact_check'
                    ).props('unelevated').style(
                        f'background: linear-gradient(135deg, {COLORS["primary"]} 0%, {COLORS["primary_hover"]} 100%); '
                        f'color: {COLORS["text_primary"]}; '
                        f'border-radius: {BORDER_RADIUS["md"]}; '
                        'font-weight: 600; '
                        'text-transform: none; '
                        f'padding: {SPACING["md"]} {SPACING["xl"]}; '
                        'box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3); '
                        'transition: all 0.2s ease;'
                    )
        
        return self
    
    def _handle_pipeline_change(self, value: str) -> None:
        """Handle pipeline selector change."""
        self._selected_pipeline = value
    
    def _handle_check_facts(self):
        """Handle check facts button click."""
        text = self.input_text_area.value.strip()
        if not text:
            ui.notify('Please enter some text to fact check.', type='negative')
            return
        # Pass both text and selected pipeline to callback
        self.on_check_facts(text, self._selected_pipeline)
    
    def _handle_clear_all(self):
        """Handle clear all button click."""
        self.input_text_area.value = ''
        self.on_clear_all()
    
    def get_text(self) -> str:
        """Get current input text."""
        return self.input_text_area.value.strip()
    
    def get_selected_pipeline(self) -> str:
        """Get currently selected pipeline type."""
        return self._selected_pipeline
    
    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable the input controls."""
        self.check_button.enabled = enabled
        self.input_text_area.enabled = enabled
        if self.pipeline_selector:
            self.pipeline_selector.enabled = enabled
    
    def clear_input(self) -> None:
        """Clear the input text."""
        self.input_text_area.value = ''
