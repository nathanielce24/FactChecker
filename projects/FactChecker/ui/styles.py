"""Modern, clean styling constants and design tokens for NiceGUI application."""

# Modern Color Palette - Refined for clarity and accessibility
COLORS = {
    # Brand & Primary
    'primary': '#3B82F6',           # Blue-500 - Main brand color
    'primary_hover': '#2563EB',     # Blue-600
    'primary_light': '#60A5FA',     # Blue-400
    
    # Semantic Colors
    'verdict_true': '#10B981',      # Emerald-500 - Success/True
    'verdict_false': '#EF4444',     # Red-500 - Error/False
    'verdict_uncertain': '#F59E0B', # Amber-500 - Warning/Uncertain
    
    # Accent Colors
    'accent': '#8B5CF6',            # Violet-500 - Claims & highlights
    'accent_light': '#A78BFA',      # Violet-400
    
    # Neutrals - Modern dark theme
    'bg_primary': '#0F172A',        # Slate-900 - Main background
    'bg_secondary': '#1E293B',      # Slate-800 - Card backgrounds
    'bg_tertiary': '#334155',       # Slate-700 - Elevated surfaces
    
    # Text Colors
    'text_primary': '#F8FAFC',      # Slate-50 - Primary text
    'text_secondary': '#CBD5E1',    # Slate-300 - Secondary text
    'text_tertiary': '#94A3B8',     # Slate-400 - Muted text
    
    # Borders & Dividers
    'border': '#334155',            # Slate-700 - Standard borders
    'border_light': '#475569',      # Slate-600 - Lighter borders
    'divider': '#1E293B',           # Slate-800 - Section dividers
}

# Design Tokens - Consistent spacing and sizing
SPACING = {
    'xs': '0.25rem',   # 4px
    'sm': '0.5rem',    # 8px
    'md': '1rem',      # 16px
    'lg': '1.5rem',    # 24px
    'xl': '2rem',      # 32px
    'xxl': '3rem',     # 48px
}

BORDER_RADIUS = {
    'sm': '0.375rem',  # 6px
    'md': '0.5rem',    # 8px
    'lg': '0.75rem',   # 12px
    'xl': '1rem',      # 16px
}

# Component-specific styling
COMPONENTS = {
    'card': {
        'bg': COLORS['bg_secondary'],
        'border': COLORS['border'],
        'radius': BORDER_RADIUS['lg'],
        'padding': SPACING['lg'],
        'shadow': '0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -1px rgba(0, 0, 0, 0.2)',
    },
    'input': {
        'bg': COLORS['bg_primary'],
        'border': COLORS['border'],
        'border_focus': COLORS['primary'],
        'text': COLORS['text_primary'],
        'placeholder': COLORS['text_tertiary'],
    },
    'button_primary': {
        'bg': COLORS['primary'],
        'bg_hover': COLORS['primary_hover'],
        'text': COLORS['text_primary'],
    },
    'button_secondary': {
        'bg': COLORS['bg_tertiary'],
        'bg_hover': COLORS['border_light'],
        'text': COLORS['text_primary'],
    },
}

# Status colors mapping
STATUS_COLORS = {
    'ready': COLORS['text_tertiary'],
    'processing': COLORS['primary'],
    'success': COLORS['verdict_true'],
    'error': COLORS['verdict_false'],
}

# Typography Scale
TYPOGRAPHY = {
    'display': {'size': '2.25rem', 'weight': '700', 'line_height': '2.5rem'},    # 36px
    'title': {'size': '1.875rem', 'weight': '700', 'line_height': '2.25rem'},    # 30px
    'heading': {'size': '1.25rem', 'weight': '600', 'line_height': '1.75rem'},   # 20px
    'subheading': {'size': '1rem', 'weight': '600', 'line_height': '1.5rem'},    # 16px
    'body': {'size': '0.875rem', 'weight': '400', 'line_height': '1.5rem'},      # 14px
    'caption': {'size': '0.75rem', 'weight': '400', 'line_height': '1.25rem'},   # 12px
}
