# mcp-random

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) server that provides tools for generating random values: integers, floats, strings, UUIDs, random choices, raw bytes, and samples from probability distributions.

Built with [rmcp](https://crates.io/crates/rmcp) and communicates over stdio transport.

## In action

![AI coin toss simulation](docs/images/trying-coin-toss.jpg)

*Finally, a large language model that doesn't have to hallucinate its coin flips. 3 Heads, 7 Tails — statistically unfortunate, but at least genuinely random. The coin doesn't care about your temperature setting.*

## Tools

### random_integer

Generate one or more random integers in a range.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min` | i64 | 0 | Minimum value (inclusive) |
| `max` | i64 | 100 | Maximum value (inclusive) |
| `count` | u32 | 1 | Number of values (1-1000) |

### random_float

Generate one or more random floating-point numbers, with optional distribution support.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `min` | f64 | 0.0 | Minimum value, inclusive (uniform only) |
| `max` | f64 | 1.0 | Maximum value, exclusive (uniform only) |
| `distribution` | string | "uniform" | `"uniform"` or `"normal"` |
| `mean` | f64 | 0.0 | Mean (normal only) |
| `std_dev` | f64 | 1.0 | Standard deviation (normal only) |
| `count` | u32 | 1 | Number of values (1-1000) |

### random_string

Generate one or more random strings from a configurable character set.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `length` | u32 | 16 | Length of the generated string |
| `charset` | string | "alphanumeric" | Character set (see below) |
| `count` | u32 | 1 | Number of strings (1-1000) |

**Built-in charsets:** `alphanumeric`, `alpha`, `lowercase`, `uppercase`, `digits`, `hex`. Any other value is treated as a custom set of characters to pick from (e.g. `"01"` for binary strings, `"abc"` to only use those three characters).

### random_uuid

Generate one or more random v4 UUIDs.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `count` | u32 | 1 | Number of UUIDs (1-1000) |

### random_choice

Pick one or more random items from a list (with replacement).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `items` | string[] | *(required)* | List of items to choose from |
| `count` | u32 | 1 | Number of picks (1-1000) |

### random_bytes

Generate random bytes encoded as hex or base64.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_bytes` | u32 | 16 | Number of random bytes (1-10000) |
| `encoding` | string | "hex" | `"hex"` or `"base64"` |

### random_sample

Sample from a named probability distribution.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `distribution` | string | *(required)* | Distribution name (see below) |
| `mean` | f64 | 0.0 | Mean (normal, log_normal) |
| `std_dev` | f64 | 1.0 | Standard deviation (normal, log_normal) |
| `lambda` | f64 | 1.0 | Rate parameter (exponential, poisson) |
| `p` | f64 | 0.5 | Probability of success (bernoulli, binomial) |
| `n` | u64 | 10 | Number of trials (binomial) |
| `count` | u32 | 1 | Number of samples (1-1000) |

**Supported distributions:**

| Distribution | Parameters used | Output type |
|---|---|---|
| `normal` | `mean`, `std_dev` | float |
| `exponential` | `lambda` | float (>= 0) |
| `bernoulli` | `p` | `"true"` / `"false"` |
| `poisson` | `lambda` | integer |
| `binomial` | `n`, `p` | integer (0..=n) |
| `log_normal` | `mean`, `std_dev` | float (> 0) |

## Output format

- **Single value** (`count=1`): returned as plain text.
- **Multiple values** (`count>1`): returned as a JSON array of strings.

## Building

```bash
cargo build --release
```

Requires Rust 1.85 or later.

## Running

The server communicates over stdio (stdin/stdout) using the MCP JSON-RPC protocol:

```bash
./target/release/mcp-random
```

### Disabling tools

Individual tools can be disabled with the `--disable` flag to reduce context pollution when not all tools are needed:

```bash
# Disable UUID and distribution sampling tools
mcp-random --disable random_uuid --disable random_sample

# Only keep integer and string generation
mcp-random --disable random_float --disable random_uuid \
           --disable random_choice --disable random_bytes \
           --disable random_sample
```

### Claude Code configuration

Add to your Claude Code MCP settings (`~/.claude/settings.json` or project-level `.claude/settings.json`):

```json
{
  "mcpServers": {
    "random": {
      "command": "/path/to/mcp-random",
      "args": []
    }
  }
}
```

With selective tool disabling:

```json
{
  "mcpServers": {
    "random": {
      "command": "/path/to/mcp-random",
      "args": ["--disable", "random_sample", "--disable", "random_bytes"]
    }
  }
}
```

## Testing

```bash
# Run all 85 unit tests
cargo test

# Run the MCP protocol integration test
python3 test_mcp.py
```

The unit tests cover:

- Core generation functions with seeded RNG for deterministic testing
- Parameter validation and error handling for all tools
- MCP tool wrappers (full round-trip through the tool handler)
- Tool disabling (single, multiple, all, nonexistent)
- CLI argument parsing
- Distribution parameter validation (invalid ranges, non-finite values, etc.)

## Dependencies

| Crate | Purpose |
|-------|---------|
| `rmcp` 0.16 | MCP server framework (stdio transport) |
| `rand` 0.9 | Random number generation |
| `rand_distr` 0.5 | Probability distributions |
| `uuid` 1 | UUID v4 generation |
| `base64` 0.22 | Base64 encoding |
| `clap` 4 | CLI argument parsing |
| `tokio` 1 | Async runtime |
| `serde` / `serde_json` | JSON serialization |
| `schemars` 0.8 | JSON Schema generation for tool parameters |
| `tracing` / `tracing-subscriber` | Logging (to stderr) |
| `anyhow` | Error handling |

## License

MIT OR Apache-2.0
