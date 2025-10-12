#!/usr/bin/env python
"""Quick fix for practice button by modifying the template"""

# Read the practice template
with open('templates/practice/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the disabled button and remove the disabled attribute
old_button = '<button type="submit" class="btn btn-primary btn-lg px-5" id="startPracticeBtn" disabled>'
new_button = '<button type="submit" class="btn btn-primary btn-lg px-5" id="startPracticeBtn">'

if old_button in content:
    content = content.replace(old_button, new_button)

    # Write back the modified content
    with open('templates/practice/index.html', 'w', encoding='utf-8') as f:
        f.write(content)

    print("Practice button enabled successfully!")
    print("The button should now be clickable.")
else:
    print("Button pattern not found in template.")

# Also add a simple script to ensure the button works
script_to_add = '''
<script>
// Ensure practice button is enabled on page load
document.addEventListener('DOMContentLoaded', function() {
    const startBtn = document.getElementById('startPracticeBtn');
    if (startBtn) {
        startBtn.disabled = false;
        console.log('Practice button enabled by script');
    }
});
</script>
'''

# Add the script before closing body tag
if '</body>' in content and 'Practice button enabled by script' not in content:
    content = content.replace('</body>', script_to_add + '</body>')

    with open('templates/practice/index.html', 'w', encoding='utf-8') as f:
        f.write(content)

    print("Script added to ensure button is enabled!")
else:
    print("Script already exists or body tag not found.")