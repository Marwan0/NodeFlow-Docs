# 📘 Node Flow — Complete System Documentation

> A visual node-based graph system for Unity, built for creating interactive quiz flows, animations, logic branching, and more — all without writing code.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Core Concepts](#core-concepts)
4. [Node Lifecycle](#node-lifecycle)
5. [All Nodes Reference](#all-nodes-reference)
6. [The Quiz System](#the-quiz-system)
7. [Connection Rules](#connection-rules)
8. [Graph Variables](#graph-variables)
9. [Creating Custom Nodes](#creating-custom-nodes)
10. [Common Patterns & Recipes](#common-patterns--recipes)

---

## System Overview

Node Flow is a **visual scripting framework** for Unity that lets you wire together logic as a **directed graph** of nodes. Each node performs one action (play a sound, show a question, wait for input, branch on a condition, etc.) and when it finishes, execution flows to the next connected node(s).

### Key Features

| Feature | Description |
|---|---|
| **Visual Editor** | Drag-and-drop node graph with zoom, pan, groups, minimap, and breadcrumbs |
| **37+ Built-in Nodes** | Flow control, quiz, animation, audio, UI, variables, signals |
| **10 Question Types** | Multiple choice, drag-drop, connect, true/false, fill-blank, ordering, hotspot, slider, audio, multi-select |
| **Parallel Execution** | One output can fan-out to many nodes; `WaitForAll` synchronizes |
| **Sub-Graphs** | Embed one graph inside another for reusable modules |
| **Graph Variables** | Bool, Int, Float, String — read/write from any node |
| **Signal System** | Wireless send/receive across the graph without connections |
| **Debug Toolbar** | Breakpoints, step execution, pause/resume, variable watch |
| **WebGL Support** | Asset reference system designed to work in WebGL builds |

---

## Architecture

![Node Flow Architecture — 3-Layer System](Images/architecture_overview.png)

The system is organized into **3 layers**:

| Layer | Components | Role |
|---|---|---|
| **Editor** | `NodeGraphEditorWindow`, `NodeGraphView`, `NodeView`, `NodeSearchWindow`, `VariablePanel`, `DebugToolbar` | Visual graph editor, drag-and-drop node creation, inspector, debugging |
| **Runtime Core** | `NodeGraph`, `NodeGraphRunner`, `NodeData`, `ConnectionData`, `GraphVariable` | Data storage (ScriptableObject), execution engine (MonoBehaviour), node base class |
| **Quiz System** | `QuizManager`, `QuizState`, `QuestionData`, `QuestionUI`, Validators | Question management, UI rendering, answer validation, state tracking |
| **Integration** | `QuizGraphBridge`, `NodeEventHolder` | Scene-level event binding, bridge between quiz and graph systems |

### File Structure

```
Assets/NodeFlow/
├── Runtime/
│   ├── Core/               ← Engine: NodeData, NodeGraph, NodeGraphRunner
│   ├── Nodes/              ← All built-in node implementations (37+)
│   │   └── Quiz/           ← Quiz-specific nodes (17)
│   ├── QuizSystem/
│   │   ├── Data/           ← QuestionData subclasses (10 types)
│   │   ├── UI/             ← QuizManager, QuestionUI, QuizState
│   │   ├── Validation/     ← IQuestionValidator + per-type validators
│   │   └── Animations/     ← Answer animations, transitions
│   ├── Components/         ← NodeEventHolder (scene binding)
│   └── Integration/        ← QuizGraphBridge
├── Editor/                 ← Node graph editor window, views, inspectors
├── Data/                   ← Example graph assets (.asset)
└── Prefabs/                ← UI prefabs
```

---

## Core Concepts

### NodeData — The Base Class

Every node inherits from `NodeData`. It's a pure C# class (not MonoBehaviour) storing configuration and implementing behavior.

**Key properties:**

| Property | Type | Description |
|---|---|---|
| `Guid` | `string` | Unique identifier |
| `Position` | `Vector2` | Editor position |
| `State` | `NodeState` | `Idle`, `Running`, `Completed`, `Failed` |
| `Runner` | `NodeGraphRunner` | Runtime executor reference |
| `Name` | `string` (abstract) | Display label |
| `Category` | `string` (virtual) | Search menu group |
| `Color` | `Color` (virtual) | Node tint |

**Key methods:**

| Method | Description |
|---|---|
| `GetInputPorts()` | Define input ports (abstract) |
| `GetOutputPorts()` | Define output ports (abstract) |
| `OnExecute()` | Your node logic (abstract) |
| `Complete()` | Call when execution finishes |
| `Reset()` | Reset to idle state |

### PortData — Defines a Port

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Unique port ID (e.g., `"output"`, `"true"`) |
| `name` | `string` | Display label |
| `direction` | `PortDirection` | `Input` or `Output` |
| `capacity` | `PortCapacity` | `Single` (default for inputs) or `Multi` (default for outputs) |
| `description` | `string` | Tooltip hint |

### NodeGraph — The Container

`NodeGraph` is a **ScriptableObject** that stores all nodes, connections, variables, and groups. Uses `[SerializeReference]` for native serialization with JSON fallback for metadata.

| Property | Type | Description |
|---|---|---|
| `Nodes` | `IReadOnlyList<NodeData>` | All node instances |
| `Connections` | `IReadOnlyList<ConnectionData>` | All wire connections |
| `Variables` | `IReadOnlyList<GraphVariable>` | Named variables |
| `Groups` | `IReadOnlyList<GroupEntry>` | Visual grouping boxes (editor) |

### NodeGraphRunner — The Executor

A **MonoBehaviour** you attach to a GameObject. Receives a `NodeGraph` asset and executes it at runtime.

**Settings:**

| Setting | Default | Description |
|---|---|---|
| `runOnStart` | `true` | Auto-run on `Start()` |
| `debugMode` | `false` | Verbose logging |

**Runtime API:**

| Method | Description |
|---|---|
| `Run()` | Start graph execution from entry node |
| `Stop()` | Stop all execution |
| `Pause()` / `Resume()` | Pause/resume execution |
| `Step()` | Execute one node, then pause |
| `BroadcastSignal(id)` | Fire a wireless signal |

### ConnectionData — The Wires

| Field | Description |
|---|---|
| `outputNodeGuid` | GUID of the source node |
| `outputPortId` | Port ID on the source (e.g., `"output"`, `"true"`, `"correct"`) |
| `inputNodeGuid` | GUID of the target node |
| `inputPortId` | Port ID on the target (e.g., `"input"`) |

---

## Node Lifecycle

![Node Lifecycle States — Idle → Running → Completed/Failed](Images/node_lifecycle_diagram.png)

### Execution Flow

1. **Runner** calls `node.Execute()`
2. `Execute()` sets `State = Running` → calls abstract `OnExecute()`
3. Node does work (sync or async via coroutine)
4. Node calls `Complete()` → `State = Completed` → fires `OnComplete` callback
5. **Runner** receives callback → looks up output port → finds connected nodes → executes them

### Branching Nodes (State → Port Mapping)

Some nodes use `State = Failed` to signal a "false" branch. The Runner maps states to output ports:

| Node Type | Completed → Port | Failed → Port |
|---|---|---|
| `ConditionalNode` | `"true"` | `"false"` |
| `QuizBranchNode` | `"true"` | `"false"` |
| `LoadQuestionNode` | `"correct"` | `"incorrect"` |
| `ScoreNode` (branch mode) | `"above"` | `"below"` |
| `EndQuizNode` (branch mode) | `"passed"` | `"failed"` |
| `StreakNode` | `"above"` | `"below"` |
| `GateNode` | `"through"` | `"blocked"` |
| `CooldownNode` | `"output"` | `"throttled"` |
| `QuizTimerNode` (wait mode) | `"expired"` | `"running"` |

### Parallel Execution

When one output port connects to **multiple** nodes, the Runner executes **all of them simultaneously**. Use `WaitForAllNode` to synchronize parallel branches back together.

---

## All Nodes Reference

![Node Flow — All Node Categories](Images/node_categories_mindmap.png)

### Flow Control Nodes

Flow Control nodes govern *how* execution proceeds through the graph. They allow branching, looping, pausing, and synchronizing parallel paths.

#### StartNode
- **Category:** Flow Control
- **Inputs:** None
- **Outputs:** `output` (Single)
- **Description:** The entry point of the graph. When the `NodeGraphRunner` starts a graph, it begins execution from the `StartNode`. Every graph must have exactly one `StartNode`.

#### EndNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** None
- **Settings:** `Message` (string)
- **Description:** Terminates the current execution path. If the `Message` setting is filled, it logs the message to the console upon completion.

#### DelayNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `output`
- **Settings:** `Duration` (float)
- **Description:** Pauses the execution flow for a specific duration in seconds. Uses Unity's coroutine system.

#### ConditionalNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `true`, `false`
- **Settings:** `Variable Type`, `Variable Name 1`, `Variable Name 2`, `Operator` (==, !=, >, <, >=, <=)
- **Description:** Compares two graph variables or specific values and branches execution based on the result. Supports Bool, Int, Float, String, and GameObject comparisons.

#### LoopNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `loop`, `done`
- **Settings:** `Loop Mode` (Count, Conditional, Infinite), `Max Iterations`, `Condition Variable`
- **Description:** Repeats execution of the nodes connected to the `loop` port. When the loop finishes (either by reaching `Max Iterations` or failing the `Condition Variable`), execution proceeds through the `done` port.

#### WaitForAllNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi - Required multiple connections)
- **Outputs:** `output`
- **Description:** A synchronization node. It waits until *all* upstream nodes connected directly to its input have fired before it proceeds. Essential for rejoining parallel execution paths.

#### GateNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `through`, `blocked`
- **Settings:** `Condition Variable` (string/bool)
- **Description:** Acts as a tollbooth. If the specified boolean graph variable is `true`, execution passes quickly through the `through` port. If `false`, it exits via `blocked`.

#### CooldownNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `output`, `throttled`
- **Settings:** `Cooldown Duration` (float)
- **Description:** Limits how often a path can be executed. If triggered while on cooldown, execution diverts to the `throttled` port. Otherwise, it resets the timer and proceeds out `output`.

#### RetryNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `output`, `exhausted`
- **Settings:** `Max Retries` (int)
- **Description:** Automatically retries executing its connected upstream node if that node fails. If the maximum retries are reached, execution diverts to `exhausted`.

#### SubGraphNode
- **Category:** Flow Control
- **Inputs:** `execute` (Multi)
- **Outputs:** `complete`
- **Settings:** `Target Graph` (NodeGraph Asset)
- **Description:** Executes another completely separate `NodeGraph` asset as a nested sub-routine. When the sub-graph reaches its `EndNode`, execution returns to the parent graph.

#### PortalNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** None (Implicitly triggers target)
- **Settings:** `Target Portal ID` (string)
- **Description:** Instantly teleports execution to another named `PortalNode` in the graph acting as an entry point. Keeps visually complex graphs clean.

#### SequenceStepNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `step_1`..N (Dynamic), `done`
- **Settings:** Steps Count (int)
- **Description:** A round-robin router. The first time it is triggered, it fires output `step_1`. The second time, `step_2`, and so on.

#### RandomBranchNode
- **Category:** Flow Control
- **Inputs:** `input` (Multi)
- **Outputs:** `out_0`..N (Dynamic)
- **Settings:** Output Ports count, Weights array (floats)
- **Description:** Randomly selects one of its active output ports based on configured probability weights.

### Action Nodes

Action nodes perform concrete logical tasks within the engine, such as altering the UI, manipulating GameObjects, or triggering animations.

#### DebugLogNode
- **Category:** Debug
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Message` (string), `Log Type` (Info, Warning, Error)
- **Description:** Prints a message to the Unity Console. Helpful for tracing graph execution.

#### ShowMessageNode
- **Category:** UI
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Target Text` (TextMeshProUGUI), `Message` (string)
- **Description:** Overwrites the text of a specific UI component.

#### SetActiveNode
- **Category:** UI
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Target` (GameObject), `Active State` (bool)
- **Description:** Enables or disables a specific GameObject in the scene.

#### SetTextNode
- **Category:** UI
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Target` (TextMeshProUGUI), `Text` (string)
- **Description:** Similar to ShowMessageNode, directly sets a TMP component's text.

#### ChangeSpriteNode
- **Category:** UI
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Target` (Image), `New Sprite` (Sprite)
- **Description:** Swaps the source image of a Unity UI Image component.

#### ButtonActionNode
- **Category:** Events
- **Inputs:** `input` (Multi)
- **Outputs:** `clicked`
- **Settings:** `Target Button` (Button)
- **Description:** Halts execution until the specified UI Button is clicked.

#### ButtonActivationNode
- **Category:** Events
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Target Button` (Button), `Interactable state` (bool)
- **Description:** Toggles the `interactable` property of a UI Button.

#### UnityEventNode
- **Category:** Events
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `On Trigger Event` (UnityEvent)
- **Description:** Fires a standard inspector-configured UnityEvent, allowing you to trigger any method on any MonoBehaviour.

#### PlaySoundNode
- **Category:** Audio
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Clip` (AudioClip), `Wait Until Finished` (bool), `Volume`, `Pitch`
- **Description:** Plays a sound clip via an AudioSource. Optionally blocks execution until the clip finishes playing.

#### AnimationNode
- **Category:** Animation
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Animator`, `Parameter Name`, `Parameter Type` (Trigger, Bool, Int, Float), `Value`
- **Description:** Passes parameters into a Unity Animator component to trigger transitions.

#### AnimationSequencerNode
- **Category:** Animation
- **Inputs/Outputs:** `input` / `output`
- **Settings:** External Sequencing Script reference
- **Description:** Triggers complex timeline-based or DOTween-based animation sequences.

#### TweenPropertyNode
- **Category:** Animation
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Target` (Transform/UI), `Property` (Position, Rotation, Scale, Alpha, Color), `Duration`, `Ease`
- **Description:** Smoothly interpolates a visual property using DOTween over a specified duration.

#### SceneNode
- **Category:** Scene
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Scene Name` (string), `Load Mode` (Single, Additive)
- **Description:** Triggers an asynchronous scene load operation.

### Variable Nodes

These nodes interact directly with the Graph's internal memory space (`GraphVariable` dictionary).

#### SetVariableNode
- **Category:** Variables
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Variable Name` (string), `Target Value`
- **Description:** Overwrites the value of a specific GraphVariable. Creates the variable if it doesn't exist.

#### CompareVariableNode
- **Category:** Variables
- **Inputs/Outputs:** `input` / `true`, `false`
- **Settings:** `Variable Name`, `Operator`, `Comparison Value`
- **Description:** Compares a variable against a static value and branches accordingly. (A simpler version of ConditionalNode).

#### MathOperationNode
- **Category:** Variables
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Target Variable`, `Operation` (Add, Sub, Mult, Div, Mod), `Amount` (float/int)
- **Description:** Performs math on a GraphVariable (e.g., Target Variable = Target Variable + Amount).

#### StringFormatNode
- **Category:** Variables
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Format String` (e.g., "Score: {0}"), `Variable references`
- **Description:** Concatenates text with real-time variable values and stores the result in a new String GraphVariable.

#### RandomIntNode & RandomFloatNode
- **Category:** Variables
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Min`, `Max`, `Target Variable Name`
- **Description:** Generates a random number between min and max and stores it in the designated variable.

### Signal Nodes (Wireless)

#### SendSignalNode
- **Category:** Signals
- **Inputs/Outputs:** `input` / `output`
- **Settings:** `Signal ID` (string)
- **Description:** Broadcasts a global message ID across the entire graph. Does not require physical wire connections.

#### ReceiveSignalNode
- **Category:** Signals
- **Inputs:** None
- **Outputs:** `fired`
- **Settings:** `Signal ID` (string)
- **Description:** Listens for a specific Signal ID. Whenever that signal is broadcasted anywhere in the graph, this node activates and fires its output.

> **Tip:** Signals act like **wireless connections** — no visible wire needed. Great for decoupling feedback chains from the main flow.

### Other Nodes

#### SaveProgressNode / LoadProgressNode
- **Category:** Save/Load
- **Inputs/Outputs:** `input` / `output`
- **Description:** Automates saving and applying the QuizState (current score, answered questions) to Unity's `PlayerPrefs`.

#### CommentNode
- **Category:** Utility
- **Description:** A purely visual node used for writing documentation and organizing the graph visually. Does not execute logic.

---

## The Quiz System

The quiz system is a full-featured assessment engine integrated with the node graph. It consists of **quiz nodes** (in the graph), **question data** (ScriptableObjects), **UI components**, and a **state manager**.

### Quiz Flow

![Quiz Flow — From Start to Results](Images/quiz_flow_diagram.png)

**Step by step:**

1. **StartQuizNode** → initializes `QuizState` (total questions, max score, optional timer), stores reference to QuizManager
2. **LoadQuestionNode** → shows a specific question via QuizManager, waits for user answer
3. QuizManager instantiates the correct **QuestionUI** for the question type
4. User interacts → UI validates via **Validator** → result reported to **QuizState**
5. QuizState fires events → LoadQuestionNode fires output ports (`correct`/`incorrect`/`complete`)
6. **EndQuizNode** → computes final score, optional pass/fail branching

### Question Types

![10 Supported Question Types](Images/question_types_grid.png)

Each question type has its own **Data class** (ScriptableObject), **UI class**, and **Validator**:

| Type | Data | UI | Validator |
|---|---|---|---|
| Multiple Choice | `MultipleChoiceQuestionData` | `MultipleChoiceUI` | `MultipleChoiceValidator` |
| Multi-Select | `MultiSelectQuestionData` | `MultiSelectUI` | `MultiSelectValidator` |
| True/False | `TrueFalseQuestionData` | `TrueFalseUI` | `TrueFalseValidator` |
| Fill in the Blank | `FillInTheBlankQuestionData` | `FillInTheBlankUI` | `FillInTheBlankValidator` |
| Drag & Drop | `DragDropQuestionData` | `DragDropUI` | `DragDropValidator` |
| Connect | `ConnectQuestionData` | `ConnectUI` | `ConnectValidator` |
| Ordering | `OrderingQuestionData` | `OrderingUI` | `OrderingValidator` |
| Hotspot | `HotspotQuestionData` | `HotspotUI` | `HotspotValidator` |
| Slider | `SliderQuestionData` | `SliderUI` | `SliderValidator` |
| Audio | `AudioQuestionData` | `AudioUI` | `AudioValidator` |

### QuestionData Base Properties

All question types share these common fields:

| Field | Type | Description |
|---|---|---|
| `questionText` | `string` | The displayed question |
| `questionType` | `QuestionType` | Enum identifying the type |
| `hints` | `string[]` | Hints shown per wrong attempt |
| `showHintAfterAttempt` | `int` | Which wrong attempt triggers hints (0 = never) |
| `maxAttempts` | `int` | Auto-correct after N wrong tries |
| `points` | `int` | Score awarded for correct answer |
| `explanation` | `string` | Shown after answering |
| `customUIPrefab` | `GameObject` | Optional per-question layout override |

### LoadQuestionNode — The Core Quiz Node (9 Output Ports)

![LoadQuestionNode — All 9 Output Ports](Images/loadquestion_ports.png)

| Port | When It Fires | UI Behavior |
|---|---|---|
| `on_load` | Immediately when question loads | **UI locked** until chain completes |
| `on_correct` | Each correct partial action (e.g., one pair in Connect) | UI stays interactive |
| `on_wrong` | Each wrong attempt | UI stays interactive |
| `on_correct_feedback` | The final answer was correct | **UI locked** while chain runs |
| `on_wrong_feedback` | A wrong attempt (not final answer) | **UI locked** while chain runs |
| `on_autocorrect_feedback` | Max attempts reached, auto-corrected | **UI locked** while chain runs |
| `correct` | Question finished — answer was correct | N/A |
| `incorrect` | Question finished — answer was wrong | N/A |
| `complete` | Question finished (always fires, either result) | N/A |

**Additional LoadQuestionNode settings:**

| Setting | Description |
|---|---|
| `questionRef` | Direct reference to QuestionData asset |
| `waitForAnswer` | If true, waits for answer before continuing |
| `trackInQuizState` | If true, records answer in QuizState |
| `enableAnimations` | Enable answer entrance animations |
| `animationType` | Scale, Slide, Fade, Bounce |
| `overrideTransitions` | Override default enter/exit transitions |
| `showHints` | Show hints on wrong attempts |
| `layoutOverridePrefab` | Custom UI prefab for this question |
| `questionContainerRef` | Parent transform to instantiate under |

### Quiz Nodes — Complete Reference

#### StartQuizNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output`
- **Settings:** `Total Questions` (int), `Max Score` (int), `Use Timer` (bool), `Time Limit Seconds` (float), `Quiz Manager Path`
- **Description:** Initializes the `QuizState` singleton. It sets up the total questions, maximum possible score, and optionally starts an overall quiz timer. Must be called before any other quiz nodes.

#### EndQuizNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output` OR `passed` / `failed` (if branching is enabled)
- **Settings:** `Action` (Complete, Reset, ShowResults), `Enable Pass/Fail Branching`, `Passing Percentage`
- **Description:** Concludes the quiz session. Can trigger the end screen UI, reset the quiz state, or branch execution based on whether the final score met a required passing percentage threshold.

#### LoadQuestionNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** (9 outputs) `on_load`, `on_correct`, `on_wrong`, `on_correct_feedback`, `on_wrong_feedback`, `on_autocorrect_feedback`, `correct`, `incorrect`, `complete`
- **Settings:** `Question Reference`, `Wait For Answer`, `Track In Quiz State`, `Show Hints`, `Enable Animations`, Layout overrides.
- **Description:** The core node of the quiz system. It instantiates the UI for a specific `QuestionData` asset, waits for the user to submit an answer, validates it, updates scoring, and fires the appropriate feedback ports depending on the answer correctness.

#### ShuffleQuestionsNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output`
- **Settings:** `Quiz Manager Reference`
- **Description:** Randomizes the order of all pending questions loaded into the `QuizManager`. Useful for creating varied playback experiences.

#### UnlockQuizUINode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output`
- **Description:** Manually unlocks the quiz interface. By default, the `LoadQuestionNode` locks the UI during feedback chains (so the user can't click things while an animation plays). This node releases that lock early if needed.

#### ScoreNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output` OR `above` / `below` (if threshold checking is enabled)
- **Settings:** `Operation` (Add, Subtract, Set, Multiply, Reset), `Amount`, `Use Check Threshold`, `Check Mode` (Points, Percentage)
- **Description:** Manipulates the current quiz score explicitly. Can also branch execution if the resulting score crosses a specific line.

#### ScoreProgressBarNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output`
- **Settings:** `Target Bar UI` (ScoreProgressBar)
- **Description:** Forces a specific `ScoreProgressBar` UI element (which shows slots for each question) to instantly update its visual state to match the internal `QuizState`.

#### TimeBonusNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output`
- **Settings:** `Points Per Second`, `Max Bonus`
- **Description:** Calculates how much time is left on the quiz timer and adds bonus points to the score.

#### QuizBranchNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `true`, `false`
- **Settings:** `Condition` (12 types, e.g., LastAnswerCorrect, TimerExpired, ScoreAbove, etc.), `Threshold`
- **Description:** Branches execution flow based on complex internal states of the quiz system.

#### AttemptBranchNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `attempt_1`, `attempt_2`, `attempt_3`... `default`
- **Settings:** `Max Handled Attempts`
- **Description:** Checks how many times the user has tried to answer the *current* question, and fires a different output port for each attempt number. Routes to `default` if the attempt number exceeds the handled count.

#### PointRouterNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `point_0`, `point_1`, `point_2`... `default`
- **Settings:** `Max Points`
- **Description:** Used primarily for multi-part questions (like connecting pairs). It routes execution based on the index of the specific answer option the user just interacted with.

#### QuizProgressNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output` OR `true` / `false`
- **Settings:** `Metric to Check` (QuestionsAnswered, CorrectAnswers, ProgressPercentage, etc.), `Comparison Operator`, `Value`
- **Description:** Evaluates a specific metric of quiz progress and can route execution conditionally.

#### StreakNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `above`, `below`
- **Settings:** `Threshold` (int)
- **Description:** Checks the user's current consecutive correct answer streak and branches execution.

#### QuizTimerNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output` OR (if mode is Wait) `expired`, `running`
- **Settings:** `Action` (Start, Stop, Pause, Resume, WaitForExpiry), `Optional Time Amount`
- **Description:** Manipulates the active global quiz timer. If set to `WaitForExpiry`, it acts as a branch check.

#### AnswerOrderToVariableNode
- **Category:** Quiz
- **Inputs:** `input`
- **Outputs:** `output`
- **Settings:** `Target GraphVariable Name`
- **Description:** Pulls the specific sequential order of answers submitted for a multi-select or ordering question, formats it as a comma-separated string, and saves it to a GraphVariable for later use.

### QuizBranch — 12 Conditions

| Condition | Description |
|---|---|
| `LastAnswerCorrect` | Was the last answer correct? |
| `LastAnswerWrong` | Was the last answer wrong? |
| `ScoreAbove` / `ScoreBelow` | Current score vs threshold |
| `CorrectPercentageAbove` / `Below` | % correct vs threshold |
| `ConsecutiveCorrectAbove` / `WrongAbove` | Streak vs threshold |
| `QuizComplete` | Quiz finished? |
| `TimerExpired` | Timer ran out? |
| `AllQuestionsAnswered` | All questions answered? |
| `AttemptCountAbove` | Attempts on current question vs threshold |

### QuizProgress — 7 Check Types

| Check | Description |
|---|---|
| `QuestionsAnswered` | Total questions answered so far |
| `CorrectAnswers` | Total correct answers |
| `WrongAnswers` | Total wrong answers |
| `ConsecutiveCorrect` | Current correct streak |
| `ConsecutiveWrong` | Current wrong streak |
| `ProgressPercentage` | % of quiz completed |
| `CorrectPercentage` | % of answers that were correct |

---

## Connection Rules

![Connection Rules — Direction, Fan-Out, Synchronization](Images/connection_rules_diagram.png)

| Rule | Description |
|---|---|
| **Output → Input only** | You can only connect an output port to an input port |
| **Output default = Multi** | Output ports allow multiple connections (fan-out) |
| **Input default = Single** | Input ports accept one connection (unless `PortCapacity.Multi`) |
| **Parallel execution** | Multiple connections from one output → all targets run simultaneously |
| **WaitForAll sync** | Reconnects parallel branches — waits for all before continuing |
| **No visual cycles** | The graph must be acyclic (Loop nodes handle their own cycle internally) |
| **Wireless signals** | `SendSignal`/`ReceiveSignal` — no visible wire needed |

---

## Graph Variables

Variables are named data slots stored on the `NodeGraph`. Nodes can read, write, and branch on them at runtime.

### Variable Types

| Type | C# Type | Example Values |
|---|---|---|
| `Bool` | `bool` | `true`, `false` |
| `Int` | `int` | `0`, `42`, `-10` |
| `Float` | `float` | `3.14`, `0.0` |
| `String` | `string` | `"hello"`, `""` |

### Factory Methods

```csharp
GraphVariable.CreateBool("isCompleted", false);
GraphVariable.CreateInt("score", 0);
GraphVariable.CreateFloat("speed", 1.5f);
GraphVariable.CreateString("playerName", "");
```

### Using `[GraphVariable]` Attribute

In custom nodes, mark a `string` field with `[GraphVariable]` to get a dropdown of all graph variables in the editor:

```csharp
[SerializeField]
[GraphVariable]          // Dropdown of existing variables
public string varName = "";

[SerializeField]
[GraphVariable(true)]    // Dropdown + "Create New..." option
public string varName = "";
```

### StringIdSelector

For nodes that need their own user-defined list of IDs (e.g., multiple named outputs):

```csharp
[SerializeField]
private StringIdSelector _mySelector = new StringIdSelector();

// Editor: shows foldout list + dropdown
// Runtime: _mySelector.SelectedId returns the picked ID
// API: .AddId(), .RemoveId(), .Contains(), .SelectByIndex(), .SelectRandom()
```

---

## Creating Custom Nodes

### Step 1: Create a New C# Script

Place it in any folder under `Assets/`. It must:
- Inherit from `NodeData`
- Be marked `[Serializable]`
- Override all abstract members

### Step 2: Minimal Custom Node

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;

namespace NodeSystem.Nodes
{
    [Serializable]
    public class MyCustomNode : NodeData
    {
        // === Configurable fields (show in inspector) ===
        [SerializeField]
        public string message = "Hello!";
        
        [SerializeField]
        public float speed = 1.5f;

        // === Required overrides ===
        public override string Name => "My Custom Node";
        public override Color Color => new Color(0.3f, 0.6f, 0.9f);
        public override string Category => "Custom";
        public override string Description => "Does something cool.";

        public override List<PortData> GetInputPorts() => new List<PortData>
        {
            new PortData("input", "Execute", PortDirection.Input)
        };

        public override List<PortData> GetOutputPorts() => new List<PortData>
        {
            new PortData("output", "Next", PortDirection.Output)
        };

        // === Your logic ===
        protected override void OnExecute()
        {
            Debug.Log($"[MyCustomNode] {message} at speed {speed}");
            Complete();  // IMPORTANT: Always call Complete() when done!
        }
    }
}
```

### Step 3: Options Checklist

| Feature | How To |
|---|---|
| **Editable parameters** | Add `[SerializeField] public` fields |
| **Variable dropdown** | `[GraphVariable]` attribute on a `string` field |
| **Multiple outputs** | Return more ports from `GetOutputPorts()` |
| **Multi-input port** | Use `PortCapacity.Multi` in `PortData` |
| **Branching** | Set `State = Completed` or `Failed`, call `OnComplete?.Invoke(this)` |
| **Async execution** | `Runner.StartCoroutine()`, call `Complete()` when done |
| **Read variables** | `Runner.Graph.GetVariable("name")` |
| **Write variables** | `Runner.Graph.SetVariable("name", "value")` |
| **Fire signals** | `Runner.BroadcastSignal("signalId")` |
| **Custom color** | Override `Color` property |
| **Search category** | Override `Category` property |
| **Tooltip** | Override `Description` property |
| **Port descriptions** | Pass `description:` arg in `PortData` constructor |
| **Dynamic ports** | Return different ports based on config (see `EndQuizNode`) |

### Async Node Example (Coroutine)

```csharp
[Serializable]
public class FadeNode : NodeData
{
    [SerializeField] public float duration = 1f;
    
    public override string Name => "Fade";
    public override string Category => "Animation";
    
    public override List<PortData> GetInputPorts() => new List<PortData>
        { new PortData("input", "Execute", PortDirection.Input) };
    
    public override List<PortData> GetOutputPorts() => new List<PortData>
        { new PortData("output", "After Fade", PortDirection.Output) };
    
    protected override void OnExecute()
    {
        Runner?.StartCoroutine(FadeCoroutine());
    }
    
    private System.Collections.IEnumerator FadeCoroutine()
    {
        yield return new WaitForSeconds(duration);
        Complete();  // Signal done after waiting
    }
}
```

### Branching Node Example

```csharp
[Serializable]
public class HealthCheckNode : NodeData
{
    [SerializeField] public int threshold = 50;
    
    public override string Name => "Health Check";
    public override string Category => "Game";
    
    public override List<PortData> GetInputPorts() => new List<PortData>
        { new PortData("input", "Execute", PortDirection.Input) };
    
    public override List<PortData> GetOutputPorts() => new List<PortData>
    {
        new PortData("healthy", "Healthy", PortDirection.Output),
        new PortData("critical", "Critical", PortDirection.Output)
    };
    
    protected override void OnExecute()
    {
        var healthVar = Runner?.Graph?.GetVariable("health");
        int health = healthVar?.GetIntValue() ?? 100;
        
        // Set state to control branching
        State = health >= threshold ? NodeState.Completed : NodeState.Failed;
        OnComplete?.Invoke(this);  // Direct invoke for branching
    }
}
```

> **Important:** Branching nodes must also be registered in `NodeGraphRunner.OnNodeComplete()` to map their `State` to the correct output port ID. Without this mapping, the runner defaults to `"output"`.

---

## Common Patterns & Recipes

### Pattern 1: Basic Quiz Flow

![Basic Quiz Flow Diagram](Images/pattern_basic_quiz_1773487901036.png)

### Pattern 2: Score Branching

![Score Branching Diagram](Images/pattern_score_branch_1773487917012.png)

### Pattern 3: Question with Feedback Chains

![Feedback Chains Diagram](Images/pattern_feedback_chain_1773487932025.png)

### Pattern 4: Adaptive Difficulty

![Adaptive Difficulty Diagram](Images/pattern_adaptive_diff_1773487945619.png)

### Pattern 5: Parallel Audio + Animation

![Parallel Sync Diagram](Images/pattern_parallel_sync_1773487969614.png)

> All three run simultaneously; WaitForAll waits for all to finish.

### Pattern 6: Signal-Based Feedback (Wireless)

![Wireless Signals Diagram](Images/pattern_signals_1773487986236.png)

> No wire between SendSignal and ReceiveSignal — it's wireless!

### Pattern 7: Loop + SequenceStep

![Loop Sequence Diagram](Images/pattern_loop_sequence_1773487999542.png)

> Each iteration fires a different step output in order (round-robin).

### Pattern 8: Attempt-Based Feedback

![Attempt-Based Branching Diagram](Images/pattern_attempt_branch_1773488013592.png)

---

> **Note:** This documentation was generated from the Node Flow source code at `Assets/NodeFlow/`. For the latest API details, refer to the XML summary comments in each source file.
