from pathlib import Path
from bs4 import BeautifulSoup, Tag

PAGE = Path('examples/login.html')

html = PAGE.read_text(encoding='utf-8')
soup = BeautifulSoup(html, 'html.parser')

forms  = soup.find_all('form')
print(f'Forms found: {len(forms)}')

for form in forms:
    fields: list[Tag] = []
    buttons: list[Tag] = []
    
    fields_temp = form.find_all(['input', 'select', 'textarea'])
    buttons.extend(form.find_all('button'))
    
    for f in fields_temp:
        if(f.get("type") == 'submit'):
            buttons.append(f)
        else:
            fields.append(f)
    
    print(f'Fields: {len(fields)}, buttons: {len(buttons)}')
    
    for field in fields:
        print(f'- {field.name}, type: {field.get("type")}')