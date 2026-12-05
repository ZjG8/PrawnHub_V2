import com.example.prawnhub_v2.VerifiedEndpointRangeModel;

import java.io.FileInputStream;
import java.io.IOException;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Locale;
import java.util.Scanner;

/** Console demonstration that invokes the application's verified model evaluator. */
public final class Main {
    private Main() { }

    public static void main(String[] args) {
        Path assetDir = args.length > 0 ? Paths.get(args[0]) : Paths.get("assets");
        VerifiedEndpointRangeModel model;
        try (FileInputStream manifest = new FileInputStream(assetDir.resolve("endpoint_range_rf_v1.manifest.properties").toFile());
             FileInputStream artifact = new FileInputStream(assetDir.resolve("endpoint_range_rf_v1.tsv").toFile())) {
            model = VerifiedEndpointRangeModel.load(manifest, artifact);
            System.out.println("Model loading: SUCCESS (manifest and artifact hashes validated)");
        } catch (IOException | RuntimeException error) {
            System.out.println("Model loading: FAILED — " + error.getMessage());
            return;
        }

        printLimitations();
        System.out.println("Enter DOC 0-45, 'r <DOC>' to repeat inference, or 'q' to exit.");
        try (Scanner input = new Scanner(System.in)) {
            while (true) {
                System.out.print("DOC> ");
                if (!input.hasNextLine()) break;
                String line = input.nextLine().trim();
                if (line.equalsIgnoreCase("q") || line.equalsIgnoreCase("quit")) break;
                boolean repeat = line.toLowerCase(Locale.ROOT).startsWith("r ");
                String value = repeat ? line.substring(2).trim() : line;
                final int doc;
                try {
                    doc = Integer.parseInt(value);
                } catch (NumberFormatException error) {
                    System.out.println("Rejected: enter a whole-number DOC from 0 through 45.");
                    continue;
                }
                try {
                    VerifiedEndpointRangeModel.EndpointRange result = model.predict(doc);
                    System.out.printf(Locale.US, "DOC %d -> predicted sample range %.9f-%.9f g%n",
                            doc, result.minimumGrams, result.maximumGrams);
                    if (repeat) {
                        VerifiedEndpointRangeModel.EndpointRange second = model.predict(doc);
                        boolean same = Double.compare(result.minimumGrams, second.minimumGrams) == 0
                                && Double.compare(result.maximumGrams, second.maximumGrams) == 0;
                        System.out.println("Repeat inference: " + (same ? "IDENTICAL" : "DIFFERENT"));
                    }
                } catch (IOException | RuntimeException error) {
                    System.out.println("Rejected: " + error.getMessage());
                }
            }
        }
        System.out.println("Demo ended.");
    }

    private static void printLimitations() {
        System.out.println("Model: prawnhub-growth-sample-range-rf v1");
        System.out.println("Algorithm: two 300-tree Random Forest regressors; log target and exp inverse.");
        System.out.println("Input: DOC days. Outputs: predicted low/high endpoints of a representative sample range.");
        System.out.println("Limitations: 6 observations from 1 culture; experimental and not validated for farm,");
        System.out.println("feeding, or harvest decisions. Not individual weights, population bounds, or a DOC63 model.");
    }
}
