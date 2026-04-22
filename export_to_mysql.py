import sqlite3
import os

def export_to_sql():
    sqlite_db = 'www/data/excerpts.sqlite'
    output_dir = 'www/data'
    
    print(f"Reading from {sqlite_db}...")
    conn = sqlite3.connect(sqlite_db)
    cursor = conn.cursor()

    cursor.execute('SELECT verse, youtube_id, youtube_title, youtube_channel, youtube_publish_date, timestamp_ms, location, transcript FROM excerpts')
    rows = cursor.fetchall()
    
    total_rows = len(rows)
    if total_rows == 0:
        print("No rows to export.")
        return

    # Split into 15,000 record chunks (around 9-10MB each)
    records_per_file = 15000
    batch_size = 500
    
    file_number = 1
    
    print(f"Exporting {total_rows} records in chunks of {records_per_file}...")
    
    for start_idx in range(0, total_rows, records_per_file):
        chunk_rows = rows[start_idx:start_idx + records_per_file]
        
        mysql_sql_file = os.path.join(output_dir, f'excerpts_part_{file_number}.sql')
        
        with open(mysql_sql_file, 'w', encoding='utf-8') as f:
            if file_number == 1:
                # Table schematics only in the first file
                f.write("DROP TABLE IF EXISTS `excerpts`;\n")
                f.write("CREATE TABLE `excerpts` (\n")
                f.write("  `id` int(11) NOT NULL AUTO_INCREMENT,\n")
                f.write("  `verse` varchar(255) DEFAULT NULL,\n")
                f.write("  `youtube_id` varchar(50) DEFAULT NULL,\n")
                f.write("  `youtube_title` varchar(255) DEFAULT NULL,\n")
                f.write("  `youtube_channel` varchar(255) DEFAULT NULL,\n")
                f.write("  `youtube_publish_date` varchar(50) DEFAULT NULL,\n")
                f.write("  `timestamp_ms` int(11) DEFAULT NULL,\n")
                f.write("  `location` varchar(50) DEFAULT NULL,\n")
                f.write("  `transcript` text,\n")
                f.write("  PRIMARY KEY (`id`),\n")
                f.write("  KEY `idx_verse` (`verse`),\n")
                f.write("  KEY `idx_publish_date` (`youtube_publish_date`)\n")
                f.write(") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;\n\n")

            for i in range(0, len(chunk_rows), batch_size):
                f.write("INSERT INTO `excerpts` (`verse`, `youtube_id`, `youtube_title`, `youtube_channel`, `youtube_publish_date`, `timestamp_ms`, `location`, `transcript`) VALUES\n")
                batch = chunk_rows[i:i+batch_size]
                values = []
                for row in batch:
                    escaped_row = []
                    for val in row:
                        if val is None:
                            escaped_row.append("NULL")
                        elif isinstance(val, (int, float)):
                            escaped_row.append(str(val))
                        else:
                            # Escape backslashes and single quotes correctly for MySQL import
                            val_str = str(val).replace('\\', '\\\\').replace("'", "''")
                            escaped_row.append(f"'{val_str}'")
                    values.append("(" + ", ".join(escaped_row) + ")")
                
                f.write(",\n".join(values) + ";\n")
                
        print(f"Created {mysql_sql_file} ({len(chunk_rows)} records)")
        file_number += 1

    conn.close()
    print("Export completed successfully.")

if __name__ == '__main__':
    export_to_sql()
