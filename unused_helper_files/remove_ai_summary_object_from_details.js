const fs = require('fs');

// Function to read JSON file
function readJSONFile(filePath) {
  return new Promise((resolve, reject) => {
    fs.readFile(filePath, 'utf8', (err, data) => {
      if (err) {
        reject(err);
      } else {
        resolve(JSON.parse(data));
      }
    });
  });
}

// Function to write JSON file
function writeJSONFile(filePath, data) {
  return new Promise((resolve, reject) => {
    const jsonString = JSON.stringify(data);
    fs.writeFile(filePath, jsonString, 'utf8', (err) => {
      if (err) {
        reject(err);
      } else {
        resolve();
      }
    });
  });
}

// Main function to process the JSON
async function processJSON(inputFilePath, outputFilePath) {
  try {
    // Read the input JSON file
    const data = await readJSONFile(inputFilePath);

    // Process each item in the JSON
    for (const [youtubeId, item] of Object.entries(data)) {
      // Remove the ai_summary object
      delete item.ai_summary;
    }

    // Write the processed data to the output file
    await writeJSONFile(outputFilePath, data);

    console.log('Processing complete. Output written to', outputFilePath);
  } catch (error) {
    console.error('An error occurred:', error);
  }
}

// Usage
const inputFilePath = 'youtube_details.json';
const outputFilePath = 'output.json';
processJSON(inputFilePath, outputFilePath);