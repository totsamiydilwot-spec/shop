import os
import re

BASE_DIR = r'c:\Users\tot.samiy\Downloads\skill\skill'

def replace_in_file(filepath, replacements):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        for old, new in replacements.items():
            content = content.replace(old, new)
            
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f'Updated: {filepath}')
    except Exception as e:
        print(f'Error reading/writing {filepath}: {e}')

# Walk through directory
for root, dirs, files in os.walk(BASE_DIR):
    if '.git' in root or '.venv' in root or 'venv' in root or '__pycache__' in root:
        continue
        
    for file in files:
        if not file.endswith(('.html', '.py', '.css', '.md', '.sh', '.yml')):
            continue
            
        filepath = os.path.join(root, file)
        
        # General replacements
        replacements = {
            'MERIDIAN': 'MERIDIAN',
            'meridian': 'meridian',
            'MERIDIAN': 'MERIDIAN',
            'MERIDIAN ID': 'MERIDIAN Account',
            'support@meridian.uz': 'support@meridian.uz',
            'meridian.uz': 'meridian.uz',
            'MERIDIAN Premium': 'MERIDIAN Collection',
            'meridian_db': 'meridian_db',
            'meridian_user': 'meridian_user',
            'meridian_password': 'meridian_password',
        }
        
        if file.endswith('.html'):
            # Specific HTML replacements
            replacements.update({
                'Mac': 'Rolex',
                '?category=mac': '?category=rolex',
                'iPad': 'Patek Philippe',
                '?category=ipad': '?category=patek-philippe',
                'iPhone': 'Audemars Piguet',
                '?category=iphone': '?category=audemars-piguet',
                'Watch': 'Omega',
                '?category=watch': '?category=omega',
                'AirPods': 'Hublot',
                '?category=airpods': '?category=hublot',
                'Aksessuarlar': 'Barchasi',
                '?category=accessories': '',
                "Premium Elektronika Do'koni": "Premium Soat Do'koni",
                'apple-nav': 'meridian-nav',
                'apple-hero-module': 'meridian-hero-module',
                'apple-footer': 'meridian-footer',
            })
            
        replace_in_file(filepath, replacements)

# Base HTML font replacement
base_html_path = os.path.join(BASE_DIR, 'templates', 'base.html')
try:
    with open(base_html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    font_link_old = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap">'
    font_link_new = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;0,700;1,400&family=Inter:wght@300;400;500;600;700&display=swap">'
    
    content = content.replace(font_link_old, font_link_new)
    
    with open(base_html_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('Updated fonts in base.html')
except Exception as e:
    print(f'Error updating base.html font: {e}')

# CSS color replacements
css_path = os.path.join(BASE_DIR, 'static', 'css', 'style.css')
try:
    with open(css_path, 'r', encoding='utf-8') as f:
        css = f.read()
        
    # CSS overrides
    css = css.replace('--bg-primary: #ffffff;', '--bg-primary: #0a0a0a;')
    css = css.replace('--bg-secondary: #f5f5f7;', '--bg-secondary: #111111;')
    css = css.replace('--bg-tertiary: #e8e8ed;', '--bg-tertiary: #1a1a1a;')
    css = css.replace('--text-primary: #1d1d1f;', '--text-primary: #f5f0e8;')
    css = css.replace('--text-secondary: #86868b;', '--text-secondary: #8a8a8a;')
    css = css.replace('--text-inverse: #ffffff;', '--text-inverse: #0a0a0a;')
    css = css.replace('--brand-blue: #0071e3;', '--brand-blue: #c9a84c;')
    css = css.replace('--brand-blue-hover: #0077ed;', '--brand-blue-hover: #e8c97a;')
    css = css.replace('--brand-black: #000000;', '--brand-black: #c9a84c;')
    css = css.replace('--border-color: #d2d2d7;', '--border-color: rgba(201, 168, 76, 0.2);')
    css = css.replace('rgba(255, 255, 255, 0.72)', 'rgba(10, 10, 10, 0.92)')
    css = css.replace('rgba(255, 255, 255, 0.85)', 'rgba(10, 10, 10, 0.85)')
    css = css.replace('background-color: #fbfbfd;', 'background-color: #141414;')
    css = css.replace('background: #fbfbfd;', 'background: #141414;')
    css = css.replace('background-color: #fff;', 'background-color: #0a0a0a;')
    css = css.replace('background: #fff;', 'background: #0a0a0a;')
    css = css.replace('background: white;', 'background: #0a0a0a;')
    css = css.replace('background-color: white;', 'background-color: #0a0a0a;')
    
    # Adding fonts
    css = css.replace("--font-stack: 'Inter'", "--font-display: 'Cormorant Garamond', Georgia, serif;\n    --font-stack: 'Inter'")
    css = css.replace("h1, h2, h3, h4, h5 {\n    font-weight: 600;", "h1, h2, h3, h4, h5 {\n    font-family: var(--font-display);\n    font-weight: 600;")
    css = css.replace("h1, h2, h3, h4, h5 {\n\tfont-weight: 600;", "h1, h2, h3, h4, h5 {\n\tfont-family: var(--font-display);\n\tfont-weight: 600;")
    
    # Additional CSS updates for buttons, etc
    css = css.replace('color: var(--text-inverse);', 'color: #0a0a0a;')
    
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print('Updated CSS colors.')
except Exception as e:
    print(f'Error updating CSS: {e}')
