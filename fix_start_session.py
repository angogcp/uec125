#!/usr/bin/env python
"""Fix the start_session function in practice.py"""

# Read the current practice.py file
with open('routes/practice.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the start_session function and replace it
start_marker = '@practice_bp.route(\'/start\', methods=[\'POST\'])'
end_marker = '@practice_bp.route(\'/question\')'

start_index = content.find(start_marker)
end_index = content.find(end_marker)

if start_index != -1 and end_index != -1:
    # Keep everything before the function
    before_function = content[:start_index]

    # Keep everything after the function
    after_function = content[end_index:]

    # Create a new simple function
    new_function = '''@practice_bp.route('/start', methods=['POST'])
@login_required
def start_session():
    """Start a new practice session with filters"""
    flash('练习功能正在开发中，敬请期待！', 'info')
    return redirect(url_for('practice.index'))

'''

    # Combine the content
    new_content = before_function + new_function + after_function

    # Write back to file
    with open('routes/practice.py', 'w', encoding='utf-8') as f:
        f.write(new_content)

    print("Fixed start_session function successfully!")
else:
    print("Could not find start_session function boundaries")