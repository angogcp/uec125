import sqlite3

conn = sqlite3.connect('db/uec125.db')
cursor = conn.cursor()
cursor.execute('SELECT question_text, COUNT(*) FROM Questions GROUP BY question_text HAVING COUNT(*) > 1')
results = cursor.fetchall()
duplicate_groups = len(results)
total_duplicates = sum(count - 1 for _, count in results)
print(f"Number of duplicate groups: {duplicate_groups}")
print(f"Total duplicate records: {total_duplicates}")

removed = 0
for text, count in results:
    if count > 1:
        cursor.execute('SELECT id FROM Questions WHERE question_text = ? ORDER BY id', (text,))
        ids = [row[0] for row in cursor.fetchall()]
        keep_id = ids[0]
        for del_id in ids[1:]:
            cursor.execute('DELETE FROM Questions WHERE id = ?', (del_id,))
            removed += 1
conn.commit()
print(f"Removed {removed} duplicate records")
conn.close()