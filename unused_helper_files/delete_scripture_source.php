<?php
// Check if 'r' and 's' parameters are set in the URL
if (isset($_GET['r']) && isset($_GET['s'])) {
    // Get the parameters
    $reference = escapeshellarg($_GET['r']);
    $youtubeId = escapeshellarg($_GET['s']);

    // Construct the command to call the Python script
    $command = "python3 /opt/yt-trans-bible-search/delete_scripture_source.py $reference $youtubeId";

    // Execute the command
    $output = shell_exec($command);

    // Display the output from the Python script
    echo "<pre>$output</pre>";
} else {
    echo "Error: Missing 'r' or 's' parameter.";
}
?>
