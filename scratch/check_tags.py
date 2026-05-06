import re

with open('c:/Users/tot.samiy/Downloads/skill/skill/templates/catalog/product_list.html', 'r', encoding='utf-8') as f:
    content = f.read()

tags = re.findall(r'\{% (.*?) %\}', content)
stack = []
for tag in tags:
    parts = tag.split()
    if not parts:
        continue
    name = parts[0]
    
    if name in ['if', 'for', 'block', 'with', 'autoescape', 'filter', 'spaceless', 'cache']:
        stack.append((name, tag))
    elif name == 'endif':
        if not stack or stack[-1][0] != 'if':
            print(f"Error: endif without if (stack: {stack})")
        else:
            stack.pop()
    elif name == 'endfor':
        if not stack or stack[-1][0] != 'for':
            print(f"Error: endfor without for (stack: {stack})")
        else:
            stack.pop()
    elif name == 'endblock':
        if not stack or stack[-1][0] != 'block':
            print(f"Error: endblock without block (stack: {stack})")
        else:
            stack.pop()
    elif name == 'endwith':
        if not stack or stack[-1][0] != 'with':
            print(f"Error: endwith without with (stack: {stack})")
        else:
            stack.pop()
    # Add others as needed

if stack:
    print(f"Unclosed tags: {stack}")
else:
    print("All tags balanced")
