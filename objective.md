# Project Objective: Claude Code as Intelligent Proxy for Data Formulator

## High-Level Vision

Enable users to interact with Microsoft's Data Formulator through **natural language conversations with Claude Code**, where Claude Code acts as both the AI inference engine and intelligent user proxy, translating plain English requests into data transformations and visualizations.

## Current State vs Desired State

### Current State
**Data Formulator's Native Workflow:**
```
User → Manual Chart Builder UI → Structured Inputs → LLM API (GPT-4/Claude) → 
Generated Code → Data Transformation → Visualization
```

**Limitations:**
- Requires understanding of Data Formulator's shelf-configuration UI
- Users must know how to structure visualization requests
- Direct manipulation of chart encodings and data fields
- Steep learning curve for non-technical users

### Desired State
**Claude Code as User Proxy:**
```
User → Natural Language Request → Claude Code CLI → 
    ↓ (understands intent)
    ↓ (generates Data Formulator operations)
    ↓ (executes transformations)
    ↓ (returns visualizations)
User ← Plain English Explanation + Visual Results
```

**Benefits:**
- **Natural conversation**: "Show me sales trends by region"
- **No UI knowledge needed**: Claude Code understands intent, not syntax
- **Iterative refinement**: "Now filter to Q4" or "Make it a bar chart instead"
- **Context awareness**: Claude Code maintains conversation history
- **Intelligent defaults**: Claude Code chooses appropriate chart types

## Core Concept: Claude Code as Intelligent Agent

Claude Code operates as a **meta-layer** above Data Formulator:

### What Claude Code Does

1. **Understands User Intent**
   - User: "I want to see which countries have the highest GDP growth"
   - Claude Code interprets: Need to filter data, calculate growth rates, sort, visualize as bar chart

2. **Translates to Data Formulator Operations**
   - Generates appropriate prompt for Data Formulator's LLM layer
   - Specifies required fields and transformations
   - Selects optimal chart type (bar, line, scatter, etc.)
   - Defines encoding mappings (x-axis, y-axis, color, size)

3. **Executes Through Data Formulator's API**
   - Calls Data Formulator's backend endpoints
   - Handles data transformation pipeline
   - Manages visualization rendering

4. **Interprets Results for User**
   - Explains what transformation was applied
   - Describes insights from the visualization
   - Suggests follow-up analyses

5. **Maintains Conversation Context**
   - Remembers previous transformations in thread
   - Enables iterative refinement: "Now show just Europe"
   - Supports backtracking: "Go back to the previous version"

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                         USER                            │
│         "Show me sales by quarter for 2024"             │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                    CLAUDE CODE CLI                       │
│  • Understands natural language intent                  │
│  • Maintains conversation context                       │
│  • Generates Data Formulator operations                 │
│  • Interprets results back to user                      │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│              DATA FORMULATOR (Backend)                   │
│  ┌─────────────────────────────────────────────┐        │
│  │  Flask API Endpoints                        │        │
│  │  • /api/transform (data operations)         │        │
│  │  • /api/visualize (chart generation)        │        │
│  └─────────────────────────────────────────────┘        │
│  ┌─────────────────────────────────────────────┐        │
│  │  LLM Integration Layer (LiteLLM)            │        │
│  │  • Code generation for transformations      │        │
│  │  • Routed through Claude Code CLI           │        │
│  └─────────────────────────────────────────────┘        │
│  ┌─────────────────────────────────────────────┐        │
│  │  Data Processing Pipeline                   │        │
│  │  • Pandas/Polars transformations            │        │
│  │  • DuckDB SQL operations                    │        │
│  │  • Vega-Lite chart specifications           │        │
│  └─────────────────────────────────────────────┘        │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  VISUALIZATION OUTPUT                    │
│  • Charts rendered in terminal/browser                   │
│  • Data transformation code                              │
│  • Natural language explanation                          │
└─────────────────────────────────────────────────────────┘
```

## Dual Role: Inference Engine + User Proxy

### Role 1: Inference Engine
**Replace Data Formulator's default LLM calls with Claude Code CLI**

When Data Formulator needs to generate transformation code:
```
Data Formulator → "Generate pandas code to calculate year-over-year growth"
       ↓
Claude Code CLI (via custom LiteLLM provider)
       ↓
Generated Python code returned to Data Formulator
```

**Integration Point:** LiteLLM custom provider routes all `claude-cli/*` model calls to local Claude Code CLI process pool.

### Role 2: User Proxy (Primary Innovation)
**Claude Code acts as intelligent conversational interface**

User interacts with Claude Code, which orchestrates Data Formulator:
```
User: "Show me revenue trends"
       ↓
Claude Code understands intent:
  - Need time-series visualization
  - Revenue field required
  - Line chart appropriate
  - Monthly/quarterly aggregation
       ↓
Claude Code generates Data Formulator API call:
  POST /api/transform
  {
    "instruction": "Group by month and sum revenue",
    "chart_type": "line",
    "encoding": {"x": "month", "y": "revenue"}
  }
       ↓
Data Formulator executes transformation
       ↓
Claude Code receives result and explains:
  "I've created a line chart showing revenue trends over time.
   Revenue grew 15% in Q3, with a peak in August at $2.3M."
```

## Key User Experience Goals

### Conversational Data Analysis

**Example Session:**

```
User: I have a CSV with customer purchase data. Show me the top products.

Claude Code: I'll analyze your data to find the top-selling products.
[Loads data into Data Formulator]
[Generates aggregation: group by product, sum quantity]
[Creates bar chart visualization]

Here are your top 5 products:
1. Widget Pro - 1,247 units
2. Gadget Plus - 892 units
3. Tool Master - 756 units
...
[Displays bar chart]

User: Now show me how sales changed over the last 6 months.

Claude Code: I'll create a time-series view of sales trends.
[Filters to last 6 months]
[Generates line chart with monthly aggregation]

Sales have grown 23% over the past 6 months, with steady growth
except for a dip in March.
[Displays line chart]

User: What caused the March dip?

Claude Code: Let me break down March by product category.
[Creates stacked bar chart for March]
...
```

### Intelligent Defaults

Claude Code should automatically:
- **Infer chart types**: Sales trends → line chart, Category comparison → bar chart
- **Choose aggregations**: Time-series → appropriate granularity, Categories → sums/averages
- **Handle missing data**: Suggest fillna strategies, outlier treatment
- **Optimize visualizations**: Auto-scale axes, choose color schemes, add labels
- **Suggest follow-ups**: "Would you like to see this broken down by region?"

### Iterative Refinement

Support natural iteration patterns:
- **"Make it bigger/smaller/different color"** → Adjust chart properties
- **"Show me the same thing for Q4"** → Filter data, regenerate
- **"Try a scatter plot instead"** → Change visualization type
- **"Add a trend line"** → Augment existing chart
- **"Go back"** → Leverage Data Formulator's thread history

## Technical Integration Points

### 1. Claude Code CLI Setup
```bash
# User installs Claude Code
npm install -g @anthropic-ai/claude-code
claude auth

# Set preferences for Data Formulator integration
claude config set data_formulator_backend "http://localhost:5000"
```

### 2. Custom LiteLLM Provider
```python
# Routes Data Formulator's LLM calls through Claude Code CLI
# Maintains process pool for performance
# Handles request/response translation
```

### 3. Data Formulator API Client (in Claude Code context)
```python
# Claude Code can call Data Formulator's REST API
# POST /api/transform - Execute data transformations
# POST /api/visualize - Generate charts
# GET /api/data - Query current data state
# POST /api/thread/branch - Create new analysis branch
```

### 4. Context Management
```
Claude Code maintains:
- Current dataset schema and sample rows
- Active transformations in thread
- User's stated analysis goals
- Conversation history for continuity
```

## Success Criteria

### Functional Requirements
- [ ] User can load data via natural language: "Load sales_data.csv"
- [ ] User can request visualizations without Data Formulator syntax: "Show me trends"
- [ ] Claude Code generates appropriate Data Formulator operations
- [ ] Results are displayed with natural language explanations
- [ ] Multi-turn conversations work: "Now filter to Q4" after initial visualization
- [ ] Users can branch/backtrack: "Go back to the previous version"

### Performance Requirements
- [ ] Response time: <5 seconds for simple transformations
- [ ] Response time: <15 seconds for complex multi-step transformations
- [ ] Concurrent support: 4-8 simultaneous analysis threads
- [ ] Context retention: Full conversation history maintained

### Quality Requirements
- [ ] Chart type selection: 90%+ appropriate choices
- [ ] Data transformations: 95%+ execute without errors
- [ ] Natural language understanding: Handles ambiguous requests gracefully
- [ ] Error recovery: Clear explanations when operations fail

## Example Use Cases

### Use Case 1: Sales Analysis
```
User: Load my sales data and show me monthly revenue
Claude Code: 
  → Loads CSV
  → Aggregates by month
  → Creates line chart
  → "Revenue grew 18% MoM on average, peaking in December"

User: Which products drove that December spike?
Claude Code:
  → Filters to December
  → Groups by product
  → Creates bar chart
  → "The top 3 products accounted for 67% of December revenue"
```

### Use Case 2: Dataset Exploration
```
User: I just got this customer dataset but don't know what's in it
Claude Code:
  → Runs df.info(), df.describe()
  → Identifies key columns
  → Suggests interesting analyses
  → "You have 10K customers across 5 regions. Would you like to see
     the distribution by region or analyze purchase patterns?"
```

### Use Case 3: Comparative Analysis
```
User: Compare our performance to last year
Claude Code:
  → Identifies date column
  → Creates year-over-year comparison
  → Calculates growth rates
  → Generates side-by-side visualization
  → "Overall 12% growth, but Q2 was down 5% - let me show details"
```

## Implementation Phases

### Phase 1: Core Infrastructure (Weeks 1-2)
- Claude Code CLI integration with Data Formulator backend
- LiteLLM custom provider for routing inference calls
- Basic API client for Data Formulator endpoints

### Phase 2: User Proxy Logic (Weeks 3-4)
- Natural language intent parsing
- Data Formulator operation generation
- Result interpretation and explanation

### Phase 3: Context Management (Weeks 5-6)
- Conversation history tracking
- Thread branching support
- Multi-turn refinement capabilities

### Phase 4: Intelligence Layer (Weeks 7-8)
- Smart chart type selection
- Automatic aggregation strategies
- Follow-up suggestion engine

### Phase 5: Polish & Testing (Weeks 9-10)
- Error handling and recovery
- Performance optimization
- User experience refinement

## Key Innovation

**This is not just routing API calls—it's creating an intelligent agent layer that makes Data Formulator accessible to anyone who can describe what they want to see in plain English.**

Instead of users needing to understand:
- Data Formulator's shelf-configuration UI
- Vega-Lite encoding specifications
- Pandas transformation syntax

They simply tell Claude Code:
- "Show me sales by region"
- "Which customers bought the most?"
- "Compare this quarter to last year"

Claude Code handles all the complexity of translating intent → operations → visualizations.

## Success Measurement

**Before (Data Formulator alone):**
- User must learn UI paradigm
- Time to first visualization: 10-30 minutes (learning curve)
- Requires understanding of data visualization concepts

**After (Claude Code proxy):**
- Zero learning curve
- Time to first visualization: <2 minutes
- Just describe what you want to see

**Target:** 10x reduction in time-to-insight for non-technical users.

---

## Summary

We are building **Claude Code as an intelligent conversational layer** that makes Data Formulator's powerful visualization capabilities accessible through natural language. Users talk to Claude Code in plain English, and Claude Code orchestrates Data Formulator's operations behind the scenes, returning both visualizations and natural language explanations.

This transforms Data Formulator from a tool that requires learning its UI and concepts into a system that anyone can use by simply describing what they want to understand about their data.
