
import org.apache.maven.artifact.versioning.ComparableVersion;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class VersionChecker {

    public static void main(String[] args) {

        if (args.length != 2) {
            System.out.println(
                "Usage: VersionChecker <input.tsv> <output.tsv>"
            );
            return;
        }

        Path inputFile = Path.of(args[0]);
        Path outputFile = Path.of(args[1]);

        int processed = 0;
        int missing = 0;

        try (
            BufferedReader reader = Files.newBufferedReader(inputFile);
            BufferedWriter writer = Files.newBufferedWriter(outputFile)
        ) {

            writer.write(
                "id\tcurrent_version\ttarget_version\tcomparison"
            );
            writer.newLine();

            String line;
            boolean firstNonEmptyLine = true;

            while ((line = reader.readLine()) != null) {

                // Ignore blank lines
                if (line.isBlank()) {
                    continue;
                }

                // Check the first non-empty line for the header
                if (firstNonEmptyLine) {
                    firstNonEmptyLine = false;

                    String firstColumn = line.split("\t", -1)[0]
                            .replace("\uFEFF", "")
                            .trim();

                    if (firstColumn.equalsIgnoreCase("id")) {
                        continue;
                    }
                }

                String[] columns = line.split("\t", -1);

                if (columns.length < 3) {
                    continue;
                }

                String id = columns[0].trim();
                String currentVersion = columns[1].trim();
                String targetVersion = columns[2].trim();

                String result;

                if (currentVersion.isEmpty() ||
                    targetVersion.isEmpty()) {

                    result = "MISSING_VERSION";
                    missing++;

                } else {

                    ComparableVersion current =
                        new ComparableVersion(currentVersion);

                    ComparableVersion target =
                        new ComparableVersion(targetVersion);

                    int comparison = target.compareTo(current);

                    if (comparison > 0) {
                        result = "TARGET_IS_NEWER";
                    } else if (comparison < 0) {
                        result = "TARGET_IS_OLDER";
                    } else {
                        result = "SAME_VERSION";
                    }

                    processed++;
                }

                writer.write(
                    id + "\t" +
                    currentVersion + "\t" +
                    targetVersion + "\t" +
                    result
                );

                writer.newLine();
            }

            System.out.println("Batch comparison completed.");
            System.out.println("Compared records : " + processed);
            System.out.println("Missing versions : " + missing);
            System.out.println("Output file      : " + outputFile);

        } catch (IOException e) {

            System.err.println(
                "Error processing version files: " + e.getMessage()
            );
        }
    }
}
