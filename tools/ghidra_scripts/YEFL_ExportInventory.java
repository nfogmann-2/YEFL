// YEFL Ghidra headless export script.
// Exports a small machine-readable inventory. It does not claim that decoded
// functions are correct; all results remain analysis candidates.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Data;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.symbol.Symbol;

import java.io.File;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.List;

public class YEFL_ExportInventory extends GhidraScript {
    private static final int MAX_ITEMS = 20000;

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String outputPath = args.length > 0 ? args[0] : "yefl_ghidra_inventory.json";
        StringBuilder json = new StringBuilder();
        json.append("{\n");
        json.append("  \"schema\": \"yefl.ghidra.inventory.v1\",\n");
        json.append("  \"program_name\": ").append(quote(currentProgram.getName())).append(",\n");
        json.append("  \"processor\": ").append(quote(currentProgram.getCompilerSpec().getLanguage().getProcessor().toString())).append(",\n");
        json.append("  \"language_id\": ").append(quote(currentProgram.getCompilerSpec().getLanguage().getLanguageID().getIdAsString())).append(",\n");
        json.append("  \"compiler_spec\": ").append(quote(currentProgram.getCompilerSpec().getCompilerSpecID().getIdAsString())).append(",\n");
        json.append("  \"image_base\": ").append(quote(currentProgram.getImageBase().toString())).append(",\n");
        json.append("  \"min_address\": ").append(quote(currentProgram.getMinAddress().toString())).append(",\n");
        json.append("  \"max_address\": ").append(quote(currentProgram.getMaxAddress().toString())).append(",\n");

        json.append("  \"memory_blocks\": [\n");
        List<String> blocks = new ArrayList<>();
        for (MemoryBlock block : currentProgram.getMemory().getBlocks()) {
            StringBuilder item = new StringBuilder();
            item.append("    {\"name\": ").append(quote(block.getName()))
                .append(", \"start\": ").append(quote(block.getStart().toString()))
                .append(", \"end\": ").append(quote(block.getEnd().toString()))
                .append(", \"size\": ").append(block.getSize())
                .append(", \"read\": ").append(block.isRead())
                .append(", \"write\": ").append(block.isWrite())
                .append(", \"execute\": ").append(block.isExecute())
                .append("}");
            blocks.add(item.toString());
            if (blocks.size() >= MAX_ITEMS) break;
        }
        json.append(String.join(",\n", blocks)).append("\n  ],\n");

        json.append("  \"functions\": [\n");
        List<String> functions = new ArrayList<>();
        for (Function function : currentProgram.getListing().getFunctions(true)) {
            Address entry = function.getEntryPoint();
            int xrefCount = 0;
            try {
                xrefCount = function.getSymbol().getReferences().length;
            } catch (Exception ignored) {
                // Xref count is supplementary; never fail the whole export.
            }
            StringBuilder item = new StringBuilder();
            item.append("    {\"name\": ").append(quote(function.getName()))
                .append(", \"entry\": ").append(quote(entry.toString()))
                .append(", \"body_size\": ").append(function.getBody().getNumAddresses())
                .append(", \"incoming_refs\": ").append(xrefCount)
                .append(", \"confidence\": \"UNKNOWN\"}");
            functions.add(item.toString());
            if (functions.size() >= MAX_ITEMS) break;
        }
        json.append(String.join(",\n", functions)).append("\n  ],\n");

        json.append("  \"symbols_sample\": [\n");
        List<String> symbols = new ArrayList<>();
        for (Symbol symbol : currentProgram.getSymbolTable().getAllSymbols(true)) {
            StringBuilder item = new StringBuilder();
            item.append("    {\"name\": ").append(quote(symbol.getName()))
                .append(", \"address\": ").append(quote(symbol.getAddress().toString()))
                .append(", \"type\": ").append(quote(symbol.getSymbolType().toString()))
                .append("}");
            symbols.add(item.toString());
            if (symbols.size() >= MAX_ITEMS) break;
        }
        json.append(String.join(",\n", symbols)).append("\n  ],\n");

        json.append("  \"defined_data_sample\": [\n");
        List<String> dataItems = new ArrayList<>();
        for (Data data : currentProgram.getListing().getDefinedData(true)) {
            StringBuilder item = new StringBuilder();
            item.append("    {\"address\": ").append(quote(data.getAddress().toString()))
                .append(", \"type\": ").append(quote(data.getDataType().getName()))
                .append(", \"value\": ").append(quote(data.toString()))
                .append(", \"confidence\": \"UNKNOWN\"}");
            dataItems.add(item.toString());
            if (dataItems.size() >= MAX_ITEMS) break;
        }
        json.append(String.join(",\n", dataItems)).append("\n  ],\n");

        int instructionCount = 0;
        List<String> instructions = new ArrayList<>();
        for (Instruction instruction : currentProgram.getListing().getInstructions(true)) {
            instructionCount++;
            if (instructions.size() < MAX_ITEMS) {
                StringBuilder item = new StringBuilder();
                item.append("    {\"address\": ").append(quote(instruction.getAddress().toString()))
                    .append(", \"length\": ").append(instruction.getLength())
                    .append(", \"text\": ").append(quote(instruction.toString()))
                    .append(", \"mnemonic\": ").append(quote(instruction.getMnemonicString()))
                    .append("}");
                instructions.add(item.toString());
            }
            if (instructionCount >= MAX_ITEMS) break;
        }
        json.append("  \"instructions_sample\": [\n")
            .append(String.join(",\n", instructions)).append("\n  ],\n");
        json.append("  \"instruction_count_sample\": ").append(instructionCount).append(",\n");

        // Optional explicit target addresses allow evidence-guided disassembly
        // instead of relying on Ghidra's inferred entry point.
        json.append("  \"targeted_disassembly\": [\n");
        List<String> targeted = new ArrayList<>();
        for (int argIndex = 1; argIndex < args.length; argIndex++) {
            String requested = args[argIndex];
            StringBuilder item = new StringBuilder();
            item.append("    {\"requested\": ").append(quote(requested));
            Address address = null;
            try {
                address = currentProgram.getAddressFactory().getAddress(requested);
            } catch (Exception ignored) {
                // Reported below as an unparseable target.
            }
            if (address == null || currentProgram.getMemory().getBlock(address) == null) {
                item.append(", \"in_memory\": false, \"disassembled\": false, \"instructions\": []}");
                targeted.add(item.toString());
                continue;
            }
            boolean disassembled = false;
            try {
                disassembled = disassemble(address);
            } catch (Exception ignored) {
                // Reported below; the target may already be defined as data.
            }
            List<String> targetInstructions = new ArrayList<>();
            Instruction instruction = currentProgram.getListing().getInstructionAt(address);
            for (int count = 0; count < 8 && instruction != null; count++) {
                StringBuilder targetItem = new StringBuilder();
                targetItem.append("      {\"address\": ").append(quote(instruction.getAddress().toString()))
                    .append(", \"length\": ").append(instruction.getLength())
                    .append(", \"text\": ").append(quote(instruction.toString()))
                    .append(", \"mnemonic\": ").append(quote(instruction.getMnemonicString()))
                    .append("}");
                targetInstructions.add(targetItem.toString());
                instruction = instruction.getNext();
            }
            item.append(", \"in_memory\": true")
                .append(", \"disassembled\": ").append(disassembled)
                .append(", \"instructions\": [\n")
                .append(String.join(",\n", targetInstructions))
                .append("\n    ]}");
            targeted.add(item.toString());
        }
        json.append(String.join(",\n", targeted)).append("\n  ],\n");

        json.append("  \"limitations\": [")
            .append(quote("Automated disassembly is unverified."))
            .append(", ")
            .append(quote("No processor architecture is confirmed by this export."))
            .append("]\n}\n");

        try (PrintWriter writer = new PrintWriter(new File(outputPath), "UTF-8")) {
            writer.print(json.toString());
        }
        println("YEFL inventory written to " + outputPath);
    }

    private static String quote(String value) {
        if (value == null) return "null";
        StringBuilder escaped = new StringBuilder(value.length() + 2);
        escaped.append('"');
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            switch (c) {
                case '"': escaped.append("\\\""); break;
                case '\\': escaped.append("\\\\"); break;
                case '\n': escaped.append("\\n"); break;
                case '\r': escaped.append("\\r"); break;
                case '\t': escaped.append("\\t"); break;
                default:
                    if (c < 0x20) {
                        escaped.append(String.format("\\u%04x", (int) c));
                    } else {
                        escaped.append(c);
                    }
            }
        }
        escaped.append('"');
        return escaped.toString();
    }
}
