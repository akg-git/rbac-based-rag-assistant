# LangChain Architecture & Runnables: Master Technical Reference

## Executive Conceptual Overview

### Historical Evolution & Architectural Shift
In early versions of LangChain (2022–2023), the framework relied on specialized wrapper classes for different tasks—such as `LLMChain`, `RetrievalQAChain`, `APIChain`, `SQLChain`, and `LLMMathChain`. As the ecosystem grew, this design pattern led to two major challenges:
1. **Interface Inconsistency**: Individual components lacked a common execution interface. Prompts used `.format()`, LLMs used `.predict()`, Retrievers used `.get_relevant_documents()`, and Output Parsers used `.parse()`. Custom glue code was required to connect any two components.
2. **Codebase Bloat**: Maintaining dozens of specialized chains created a steep learning curve and heavy codebase overhead.

To resolve this, LangChain introduced the **`Runnable`** interface (v0.1+), standardizing all components under a unified abstract base class.

### The 4 Principles of the Lego Block Analogy
1. **Unit of Work**: Every component performs a single, well-defined data processing task.
2. **Common Interface**: All runnables implement standard methods (`invoke`, `batch`, `stream`, `ainvoke`, `abatch`, `astream`).
3. **Interconnectivity**: The output of Runnable A automatically matches the expected input of Runnable B.
4. **Nested Composition**: A chain composed of multiple runnables is itself a valid `Runnable`.

---

## High-Level & Low-Level System Design

```text
====================================================================================
1. UNSTANDARDIZED LEGACY ARCHITECTURE (Manual Glue Code Required)
[Input Dict] ──> Prompt.format() ──> [Formatted Str] ──> LLM.predict() ──> [Raw Output] ──> Parser.parse()

====================================================================================
2. STANDARDIZED RUNNABLE INHERITANCE HIERARCHY
                                ┌──> PromptTemplate (inherits Runnable)
                                │
[Abstract Base Class: Runnable] ┼──> BaseChatModel  (inherits Runnable)
                                │
                                ├──> OutputParser   (inherits Runnable)
                                │
                                └──> VectorRetriever(inherits Runnable)

====================================================================================
3. STANDARDIZED RUNNABLE DATA PIPELINE (LCEL Unix Pipe Composition)
[Input Dict] ──> [PromptTemplate (.invoke)] ──> [Formatted PromptValue] ──> [BaseChatModel (.invoke)] ──> [AIMessage] ──> [OutputParser (.invoke)] ──> [Structured Output]
====================================================================================
```

### Flow Architecture & Data Lifecycle
- **Input Stage**: Accepts primitives (`str`, `dict`, `list`) or structured domain objects (`PromptValue`, `Document`).
- **Standard Interface Methods**:
  - `invoke`: Synchronous single-item execution.
  - `batch`: Parallel multi-item execution.
  - `stream`: Iterative token/chunk streaming.
  - `ainvoke` / `abatch` / `astream`: Asynchronous coroutine equivalents.

---

## Core Component Analysis & Parameter Reference

### Key Classes & Modules

| Component / Class | Inherits From | Core Interface Methods | Operational Purpose |
| :--- | :--- | :--- | :--- |
| **`Runnable`** | `ABC` | `.invoke()`, `.batch()`, `.stream()` | Abstract base class defining common execution contracts. |
| **`RunnableSequence`** | `Runnable` | `.invoke(input)` | Chains runnables serially in a linear execution pipeline. |
| **`RunnableParallel`** | `Runnable` | `.invoke(input)` | Executes a dictionary of runnables concurrently on identical inputs. |
| **`RunnablePassthrough`**| `Runnable` | `.invoke(input)` | Passes input data forward without modification. |
| **`RunnableLambda`** | `Runnable` | `.invoke(input)` | Converts custom Python functions into compatible runnables. |
| **`RunnableBranch`** | `Runnable` | `.invoke(input)` | Evaluates conditional rules to route execution dynamically. |

---

## Task-Specific Runnables vs. Runnable Primitives

```text
====================================================================================
1. RUNNABLE SEQUENCE (Serial Execution Pipeline / LCEL Pipe)
[Input Dict] ──> [PromptTemplate] ──> [ChatModel] ──> [OutputParser] ──> [Result Str]

====================================================================================
2. RUNNABLE PARALLEL & PASSTHROUGH (Concurrent Execution Pattern)
                       ┌──> [RunnablePassthrough] ───────────────────────────> ["joke": Raw Joke] ──┐
[Input: Topic] ──> [Joke Chain] ──┤                                                                 ├──> [Dict Output]
                       └──> [Summary Chain: Prompt 2 ──> LLM ──> Parser] ──> ["explanation": Text] ──┘

====================================================================================
3. RUNNABLE LAMBDA (Custom Python Logic Embedding)
[Joke Generation Chain] ──> [Parallel Block] ├──> [RunnablePassthrough] ─────────────> ["joke": Text]
                                              └──> [RunnableLambda: word_counter] ──> ["word_count": Int]

====================================================================================
4. RUNNABLE BRANCH (Conditional Routing Logic)
                                              ├── (If word_count > 300) ──> [Summarization Chain]
[Input Topic] ──> [Report Generation Chain] ──┼
                                              └── (Default / Else)     ──> [RunnablePassthrough]
====================================================================================
```

### Side-by-Side Primitives Comparison Matrix

| Primitive Class | Syntax Example | Input Payload | Output Payload | Best Used For |
| :--- | :--- | :--- | :--- | :--- |
| **`RunnableSequence`** | `chain1 \| chain2` | `Any` | `Any` | Serial step-by-step pipeline execution. |
| **`RunnableParallel`** | `RunnableParallel({"a": c1})` | `Any` | `Dict[str, Any]` | Concurrent processing & multi-output aggregation. |
| **`RunnablePassthrough`**| `RunnablePassthrough()` | `Any` | `Any` (Unchanged) | State preservation in dictionary chains. |
| **`RunnableLambda`** | `RunnableLambda(func)` | `Any` | `Any` | Custom inline Python data transformations. |
| **`RunnableBranch`** | `RunnableBranch((cond, c1), def)`| `Any` | `Any` | Rule-based dynamic conditional routing. |

---

## Production Code Implementation & Runnable Patterns

### Pattern 1: Fundamental Object-Oriented Implementation of `Runnable`
```python
from abc import ABC, abstractmethod
from typing import Any, List, Dict

class CustomRunnable(ABC):
    @abstractmethod
    def invoke(self, input_data: Any) -> Any:
        pass

class MockPromptTemplate(CustomRunnable):
    def __init__(self, template: str):
        self.template = template

    def invoke(self, input_data: Dict[str, str]) -> str:
        return self.template.format(**input_data)

class MockLLM(CustomRunnable):
    def invoke(self, prompt_text: str) -> Dict[str, str]:
        return {"response": f"LLM Output for prompt: '{prompt_text}'"}

class MockStrOutputParser(CustomRunnable):
    def invoke(self, llm_output: Dict[str, str]) -> str:
        return llm_output.get("response", "")

class RunnableConnector(CustomRunnable):
    def __init__(self, runnables: List[CustomRunnable]):
        self.runnables = runnables

    def invoke(self, input_data: Any) -> Any:
        current_data = input_data
        for runnable in self.runnables:
            current_data = runnable.invoke(current_data)
        return current_data

# Usage
prompt = MockPromptTemplate("Explain {topic} simply.")
llm = MockLLM()
parser = MockStrOutputParser()
chain = RunnableConnector([prompt, llm, parser])
print(chain.invoke({"topic": "Generative AI"}))
```

### Pattern 2: LCEL Pipeline Execution (`.invoke`, `.batch`, `.stream`)
```python
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

load_dotenv()

prompt = PromptTemplate.from_template("Summarize {topic} in one sentence.")
model = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
parser = StrOutputParser()

chain = prompt | model | parser

# Invoke
print(chain.invoke({"topic": "Quantum Computing"}))

# Batch
print(chain.batch([{"topic": "Photosynthesis"}, {"topic": "Blockchain"}]))

# Stream
for chunk in chain.stream({"topic": "Black Holes"}):
    print(chunk, end="", flush=True)
```

### Pattern 3: `RunnableParallel` & `RunnablePassthrough`
```python
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel, RunnablePassthrough
from langchain_openai import ChatOpenAI

model = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
parser = StrOutputParser()

joke_chain = PromptTemplate.from_template("Write a short joke about {topic}.") | model | parser
explanation_chain = PromptTemplate.from_template("Explain this joke:
{joke}") | model | parser

parallel_pipeline = RunnableParallel({
    "joke": RunnablePassthrough(),
    "explanation": explanation_chain
})

full_chain = joke_chain | parallel_pipeline
print(full_chain.invoke({"topic": "Cricket"}))
```

### Pattern 4: `RunnableLambda` & `RunnableBranch`
```python
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableBranch, RunnablePassthrough, RunnableLambda
from langchain_openai import ChatOpenAI

model = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)
parser = StrOutputParser()

report_chain = PromptTemplate.from_template("Write a report on {topic}.") | model | parser
summarize_chain = (lambda x: {"text": x}) | PromptTemplate.from_template("Summarize:
{text}") | model | parser

branch_chain = RunnableBranch(
    (lambda x: len(x.split()) > 300, summarize_chain),
    RunnablePassthrough()
)

pipeline = report_chain | branch_chain
print(pipeline.invoke({"topic": "Energy Transition"}))
```

---

## Quick-Reference Summary & Self-Check

### Key Takeaways
1. **Unified Execution Interface**: All LangChain components inherit from `Runnable`, exposing `.invoke()`, `.batch()`, and `.stream()`.
2. **Composition via LCEL**: Pipe syntax (`|`) constructs a `RunnableSequence` dynamically.
3. **Flow Control Primitives**: Use `RunnableParallel` for multi-task concurrency, `RunnablePassthrough` to preserve original state, `RunnableLambda` for custom Python functions, and `RunnableBranch` for dynamic routing.

### Transcript


## Translated English Transcription

# Chapter 1: Introduction
Hey everyone! My name is Nitesh, and welcome to my YouTube channel.

In this video, we're going to continue our LangChain playlist. In the previous video, we discussed Chains and how they work internally. To truly understand how Chains work, you first need to understand Runnables. That's exactly what we're going to cover today.

Let me give you a quick introduction to today's topic. This is a highly technical video, but it's also extremely important. If you watch this video from beginning to end and understand everything, you'll develop a much deeper understanding of LangChain as a framework. You could say that you'll become quite comfortable working with LangChain.

However, there's one thing I'm not entirely sure about: how well I've managed to explain this topic in the video.

While preparing it, I conducted extensive research. I went through the documentation for LangChain versions 1, 2, and 3 to understand why Runnables exist in the first place and what problems they were designed to solve.

After completing all that research, I tried to incorporate my findings into this video. I also wrote code from scratch and explained the concepts through practical examples.

Honestly, after putting all this together, I'm still unsure whether I've managed to create a good video.

So, I'd request you to watch it completely and share your feedback. I'm a little confused about how this video has turned out. But if you manage to understand everything, I believe you'll really enjoy the concepts we're going to explore.

Let's get started!

Before we begin, let's quickly recap what we covered in the previous video because today's topic is closely connected to it.
# Chapter 2: Recap
In the previous video, we learned how to build Chains in LangChain.

I explained that Chains are one of the most important components of LangChain. We discussed what Chains are, why we need them, and how to build three different types:
1. Sequential Chains
2. Parallel Chains
3. Conditional Chains
Today, we're going to explore another important concept called Runnables.

Runnables are important because Chains can function the way they do internally largely because they are built using Runnables.

I know this might not make much sense at this point, but think of it this way: if you want to use Chains effectively, you need to understand the concept of Runnables. Without understanding Runnables, you won't be able to use Chains to their full potential.

Throughout this video, I'll explain:
- What Runnables are.
- Why we need them.
- The different types of Runnables available in LangChain.
Let's begin!
# Chapter 3: Why Do Runnables Exist?
Before understanding what Runnables are, we first need to understand why they were introduced.

For that, let's take a step back in time.
The emergence of LLM-based applications
It was around 2022, when ChatGPT was released in November.

Around the same time, OpenAI made its APIs publicly available. This meant that developers could interact with OpenAI's APIs and build their own LLM-based applications.

The LangChain team realised something important around this time.

They anticipated that demand for LLM-based applications would grow significantly in the future. As LLMs became more powerful, they would become increasingly capable of understanding human language and generating relevant responses.

They predicted that many future applications would use LLMs to perform different tasks.

And that prediction turned out to be correct.

Today, almost every company has its own chatbot, which is essentially an LLM-based application.

We also have PDF readers that allow users not only to read documents but also to ask questions about their contents.

On top of that, several AI agents have entered the market, using LLMs to perform their tasks.

The LangChain team recognised this growing demand and thought:

What if we build a framework that makes developing LLM-based applications easier?

But to build such a framework, they first needed to identify what developers actually needed.
Problem 1: Different LLM providers have different APIs
The LangChain team observed that OpenAI wasn't the only company developing LLMs.

Other companies were entering the market as well, including Anthropic, Google, and Mistral.

Each company had its own LLMs, and the problem was that their APIs behaved differently.

So the LangChain team came up with an idea:

What if we build a framework that allows developers to interact with the APIs of different LLM providers through a common interface?

In other words, developers should be able to communicate with different companies' LLMs without having to make significant changes to their application code.

That's what LangChain aimed to solve.

The team created different classes for different LLM providers, making it possible to interact with their APIs with minimal code changes.

This was the first major problem they addressed.

As a result, LangChain became popular, and developers started using it to build LLM-based applications.
Problem 2: Building an LLM application involves much more than calling an LLM
Over time, the LangChain team identified another problem.

They realised that when developers build LLM-based applications, interacting with the LLM through an API is only a small part of the entire development process.

There are many other tasks involved.

Let's take a PDF reader as an example.

Suppose you're building an application that allows users to upload a PDF and ask questions about it.

The development process would involve several steps:

1. Load the document: First, you need to load the PDF. For example, the document might be stored in the cloud, so you need to retrieve it from there.

2. Split the document: Next, divide the document into smaller sections based on chapters, pages, or paragraphs.

3. Generate embeddings: Generate embeddings for each of these smaller sections.

4. Store embeddings: Save those embeddings in a database, typically a vector database.

5. Retrieve relevant information: Use a retriever to perform semantic searches whenever a user submits a query. It identifies and returns the chunks most relevant to that query.

6. Generate an answer: Send the retrieved chunks to the LLM and ask it to generate an appropriate response.

7. Display the result: Finally, return the LLM's response and display it to the user.

As you can see, interacting with the LLM is just one task in this entire workflow.

There are several other important components involved, such as document loading, text splitting, embedding generation, vector storage, semantic retrieval, and presenting the final output.

The LangChain team realised that until then, they had primarily focused on helping developers interact with LLMs.

But what if they could also help developers with all the other tasks required to build an LLM-based application?

That would make LangChain an even more powerful framework and encourage more developers to adopt it.
LangChain's solution: A collection of reusable components
The LangChain team decided to create components for all the important tasks involved in building LLM-based applications.

For example:
- Document loaders for loading documents.
- Text splitters for dividing documents into smaller sections.
- Embedding model components for generating embeddings.
- Vector store components for storing embeddings.
- Retrievers for retrieving relevant information.
- Output parsers for processing model responses.
- Memory components for maintaining conversational context.
Over time, the LangChain team studied different types of LLM applications, broke their workflows down into individual components, and created helper classes for those components.

As a result, LangChain didn't just provide support for interacting with LLMs. It also provided almost everything else developers needed to build complete LLM-based applications.

Now, as a developer, I could simply pick the components I needed, connect them, and build different types of LLM-based applications.

Let me demonstrate this with two coding examples.
Example 1: A simple LLM application
The first example is a very basic LLM application.

The workflow is straightforward:
- Ask the user to provide a topic.
- Use that topic to generate a prompt.
- Send the prompt to the LLM.
- Display the LLM's response to the user.
That's it.
Example 2: A PDF reader application
The second example is the PDF reader workflow we discussed earlier.

I'll show you how to implement that entire workflow using LangChain components.

The purpose of these examples is to demonstrate how much easier application development becomes when these reusable components are already available.

Let's first look at the simple LLM application.
# Chapter 4: Building a Simple LLM Application
You've already seen this code in the previous video. I'm showing it again just to refresh your understanding of the workflow.

Here, we're creating an LLM using LangChain's LLM component.

Notice that we're not using a chat model in this example. We're going back to the earlier approach, when we used traditional LLM interfaces instead of chat models.

Next, we're creating a prompt using LangChain's Prompt Template component.

Here's what happens:
1. We ask the user to enter a topic.
2. We pass that topic to the prompt template.
3. The prompt template generates a formatted prompt.
4. We send the formatted prompt to the LLM.
5. We call the LLM's predict() method to generate a response.
6. Finally, we display the response to the user.
As you can see, using just two components — the LLM component and the Prompt Template component — we've managed to build a simple LLM application quite easily.
Building a PDF reader using LangChain components
Now let's look at the PDF reader application.

The workflow is exactly the same as the one I illustrated earlier.

First, we need to load the document.

For this example, let's assume that instead of a PDF, we're working with a text file.

We use LangChain's TextLoader, which is available under its document loaders, to load the document.

Next, we use the RecursiveCharacterTextSplitter component to divide the entire document into smaller chunks.

After that, we use the VectorStore component.

As you can see, LangChain provides different types of vector stores through this component.

We use it to generate embeddings for all the smaller text chunks and store those embeddings in a vector database.

So far, we've completed the following steps:
- Loaded the document.
- Split it into smaller chunks.
- Generated embeddings.
- Stored the embeddings in a vector database.
Now, we need to create a retriever that can perform semantic searches.

Once the retriever is ready, the user submits a query.

The retriever converts that query into an embedding and performs a semantic search against the vector database.

It then retrieves the text chunks that are most relevant to the user's query.

Now that we have the retrieved text, we bring in the LLM component again.

We create a prompt containing two things:
- The user's original query.
- The relevant text retrieved from the document.
We send this prompt to the LLM, generate an answer, and display it to the user.

You might not understand all the code right now because we haven't covered RAG implementation from a coding perspective yet.

But I hope you can at least see how these components work together.

With the help of these components, we're able to build a relatively complex application using just around 36 lines of code.

That's the main point I want to demonstrate: by providing reusable components, LangChain has made it significantly easier for developers and AI engineers to build LLM-based applications.

So far, everything seems to be working perfectly.

The LangChain team has created different components, and AI engineers are connecting and combining them in different ways to build various LLM-based applications.

But now comes the real Eureka moment.
The Eureka moment: Identifying a common pattern
The LangChain team noticed something very interesting.

When AI engineers connect different components to build LLM-based applications, certain tasks appear repeatedly across almost every application.

One such common task is creating a prompt and sending it to an LLM.

This happens in practically every type of LLM application.

It doesn't matter whether you're building:
- A chatbot.
- A PDF reader.
- An AI agent.
You'll almost always need to create a prompt and send it to an LLM.

The LangChain team realised that developers were performing this task manually every time.

Let's understand what that means from a coding perspective.

First, you create a Prompt Template.

Then, you create an LLM.

Next, you call the format() function on the Prompt Template to generate the actual prompt.

Finally, you pass that generated prompt to the LLM's predict() method to obtain the response.

All these steps require manual coding.

The team thought:

What if we automate this entire process?

Imagine having a built-in function where you simply provide:
- Your LLM.
- Your Prompt Template.
You then call that function, and behind the scenes it automatically:
1. Generates the prompt using the Prompt Template.
2. Sends the generated prompt to the LLM.
3. Returns the final result directly to you.
This would make the developer's job much easier because another layer of abstraction would take care of the repetitive work.

The LangChain team called this concept Chains.

Why Chains?

Because essentially, you're connecting two or more components to create a pipeline or workflow.

You're linking multiple components together so that they can work as a single unit.

That's why these built-in functions, which connect two or more components, were called Chains.

One of the simplest examples is an LLM Chain.

Its job is straightforward: you provide an LLM and a Prompt Template, and it automatically generates the prompt and sends it to the LLM.
Understanding LLM Chain through code
Let's compare our earlier implementation with the LLM Chain approach.

Previously, we manually created:
- An LLM.
- A Prompt Template.
- A formatted prompt using format().
- An LLM response using predict().
Now, notice what we're doing.

We're calling a built-in function called LLMChain and providing just two things:
1. Our LLM.
2. Our Prompt Template.
We don't manually call the format() function.

We don't manually call the predict() function either.

We simply run the Chain, provide the topic, and everything happens automatically behind the scenes.

The prompt is generated, passed to the LLM, and the result is returned to us.

We can then display that result to the user.

So, by using LLM Chain, we eliminate the manual steps and make the implementation much simpler.

And that was a major Eureka moment for the LangChain team.
# Chapter 5: Different Types of Chains
The LangChain team didn't stop after creating LLM Chain and Retrieval QA Chain.

They continued analysing different use cases. Whenever they identified a task that was repeatedly required across different applications, they started creating a dedicated Chain to handle it.

I've included a list of the ten most commonly used Chains here, but this isn't a complete list. LangChain has many more Chains available.

Let's look at a few examples.
1. Simple Sequential Chain
A Simple Sequential Chain allows you to combine two or more LLM Chains into one larger Chain.

Suppose you want to build an application with the following workflow:
- The user provides a topic.
- The application generates a joke based on that topic.
- It then generates an explanation of the joke.
Notice that we're interacting with the LLM twice.

The first interaction generates the joke, while the second generates its explanation.

One LLM Chain handles the joke-generation task, and another handles the explanation task.

We then connect these two Chains using a Simple Sequential Chain.

This is essentially how LangChain approached different use cases: whenever a task could be handled through a reusable Chain, they created a dedicated Chain function.
2. Sequential Chain
Another available option is Sequential Chain.

It also allows you to connect multiple LLM Chains, but it supports working with multiple inputs and multiple outputs.
3. Other specialised Chains
LangChain also provides different Chains for specific tasks.

For example:
- SQL Database Chain: For interacting with SQL databases.
- API Chain: For working with APIs.
- LLM Math Chain: For solving mathematics-related problems.
You get the idea.

The LangChain team believed they had discovered a powerful approach: combine different components to create reusable Chains, and then let AI engineers use those Chains to build LLM-based applications more easily.

However, they hadn't anticipated one major problem that would eventually emerge.

Let's understand what happened.
# Chapter 6: Problems with Chains
Over time, the LangChain team created too many Chains.

As they discovered more use cases, they kept creating new Chains to address each one.

If you look at LangChain's documentation, you'll find a very large collection of Chain implementations.

Having so many Chains introduced two major disadvantages.
Problem 1: The codebase became too large
The first disadvantage was that LangChain's codebase became significantly larger.

Maintaining a large codebase is difficult because the team has to continuously maintain and manage all those implementations.

That creates a considerable maintenance burden.
Problem 2: The learning curve became steep
The second problem affected developers who were new to LangChain.

They struggled to understand which Chain should be used for which use case.

Think about it: if a framework offers 50 different types of Chains, you need to understand what each one does and when to use it.

Learning all those implementations takes time.

Consequently, the learning curve for LangChain became much steeper.

The team initially believed that Chains would make LangChain an even more powerful library. But over time, the opposite problem emerged.

The codebase became heavier, and learning LangChain became more difficult for new AI engineers.

There's something slightly ironic about this situation.

The team wanted to make developers' lives easier, but in the process of trying to help them, they ended up making LangChain more complicated for beginners.

Let's understand why this happened.
What was LangChain actually trying to achieve?
The team's original intention was quite simple.

They had already created numerous components in LangChain:
- An LLM component.
- A Prompt Template component.
- Parsers.
- Retrievers.
- And several other components.
Their goal was to allow AI engineers to connect these components seamlessly and create flexible workflows of any complexity.

Think of it like building something with LEGO blocks.

Every component should behave like an individual LEGO block. Developers should be able to connect multiple blocks in different ways and create whatever structure they need.

That was the original vision.

However, to achieve this, the team relied on Chains and ended up creating too many specialised implementations.

This increased the size of the codebase and made the framework harder to learn.

But why did they need so many different Chains in the first place?
The underlying problem: Components were not standardised
The biggest reason was that LangChain's components were not standardised.

By standardised, I mean that all these components did not follow the same set of rules or conventions.

They had been developed independently and behaved differently.

Let me explain this with an example.

Consider the different methods required to interact with various components:
Component	Method
LLM	predict()
Prompt Template	format()
Retriever	get_relevant_documents()
Parser	parse()
As you can see, every component has its own method for performing its task.

The fundamental problem was that these components had not originally been designed to connect seamlessly with one another.

Now, when the LangChain team wanted to connect two or more components, they had to write additional functions manually to make them work together.

For example, suppose you want to connect an LLM and a Prompt Template.

Since their interfaces weren't designed to work directly together, you needed to write custom code to connect them.

That's how LLM Chain came into existence.

Similarly, for a retrieval workflow, you needed to combine several components.

Since those components weren't inherently compatible, you had to write additional code to establish compatibility.

That custom implementation eventually became Retrieval QA Chain.

The LangChain team had to repeat this process for different use cases.

Every time they encountered a new workflow, they needed to create another custom function or Chain.
What should have happened instead?
Ideally, all the components should have followed the same set of standards from the beginning.

If they had shared a common interface, developers could have connected them seamlessly without writing custom integration code every time.

There would have been no need to create so many specialised functions just to connect different components.

And that was the fundamental mistake in the original design.

The components weren't standardised when they were initially created. Consequently, when the team later tried to combine them into Chains, they had to write a lot of custom code and create numerous additional functions.

Eventually, the LangChain team recognised this limitation.

They realised that they needed to redesign these components and ensure that all of them followed a common standard so they could connect seamlessly.

And how could they achieve that?

Through Runnables.

I've taken quite a bit of time explaining the background because I want you to understand why Runnables were introduced, rather than simply memorising their definition.

Now let's move on to the actual concept.
# Chapter 7: What Are Runnables?
In very simple terms, you can think of a Runnable as a unit of work.

Every Runnable in LangChain has a specific purpose. It performs a particular task.

You provide some input to a Runnable, it processes that input, and then returns an output.

That's the first characteristic of a Runnable.

Let's understand the remaining characteristics.
1. Every Runnable follows a common interface
The second characteristic is that every Runnable in LangChain follows a common interface.

This means that all Runnables provide the same set of standard methods.

One of the most commonly used methods is called invoke().

Using invoke(), you can provide an input to a Runnable, and it processes that input and returns an output.

Similarly, there is another method called batch().

Using batch(), a Runnable can process multiple inputs together and return multiple outputs.

Another method is called stream().

It allows you to receive streaming output from a Runnable instead of waiting for the entire response to be generated.

So, the fundamental idea is that all Runnables follow a common interface and provide standard methods with consistent names and behaviour.

For example, invoke() is available across Runnables.
2. Runnables can be connected to create complex workflows
The third characteristic follows naturally from the second one.

Since all Runnables follow a common interface, they can be connected to one another.

This allows you to build and execute workflows of practically any complexity.

Suppose you have two Runnables:
- R1
- R2
Both are designed to work with the same interface, so you can connect them.

The biggest advantage is that the output of R1 automatically becomes the input for R2.

Now suppose you introduce a third Runnable, R3.

You can connect that as well.

In this case:
- R1 produces an output.
- That output becomes the input for R2.
- R2 produces another output.
- That output becomes the input for R3.
This way, you can connect multiple Runnables and create increasingly complex workflows.
3. A workflow created from Runnables is also a Runnable
Here's the fourth and perhaps most interesting characteristic.

When you connect multiple Runnables to create a workflow, the resulting workflow itself becomes a Runnable.

For example, suppose you create one workflow by connecting R1, R2, and R3.

Then you create another workflow by connecting R4 and R5.

Both resulting workflows are themselves Runnables.

That means you can connect these two workflows as well.

And that's the most powerful part of the entire concept.

You can keep combining individual Runnables and larger workflows to create increasingly complex structures.
Understanding Runnables through LEGO blocks
If you want a visual analogy to understand Runnables, imagine LEGO blocks.

LEGO blocks follow exactly the same four principles.

Let's go through them.

Principle 1: Every block has a purpose.

Just like Runnables, LEGO blocks are individual building units.

A LEGO kit contains different types of blocks:
- Single blocks.
- Wedge-shaped blocks.
- U-shaped blocks.
- L-shaped blocks.
Each block has its own purpose, just like every Runnable performs a specific task.

Principle 2: All blocks follow a common interface.

Although LEGO blocks have different shapes and structures, they follow the same basic connection standard.

If you look at LEGO blocks, you'll notice that they have connecting structures on top and corresponding connection points.

These allow different blocks to fit together.

That's similar to how all Runnables follow a common interface.

Principle 3: Blocks can be connected.

Just as you can connect different Runnables, you can connect different LEGO blocks to create larger structures.

You can combine blocks in different ways depending on what you want to build.

Principle 4: The resulting structure can also be connected to other blocks.

Suppose you connect two LEGO blocks to create one structure.

Then you connect another two blocks to create a second structure.

Both resulting structures can themselves be treated as larger LEGO building units because they still have the necessary connection interfaces.

You can connect these two structures again to create something even more complex.

That's exactly how Runnables work in the LangChain ecosystem.

I know you might still not have a complete understanding of Runnables just from this explanation.

So here's the best part: we're now going to move from what Runnables are to how they work.

I'll write the code from scratch and demonstrate how Runnables are created.

Once you write and understand the code yourself, you'll get a much clearer picture of what Runnables actually mean.
# Chapter 8: Practical Code Demonstration
Now we're going to implement everything we've discussed so far through code.

We'll start completely from scratch.

First, I'll create two classes:
1. An LLM class.
2. A Prompt Template class.
Using these two classes, we'll build a small LLM application.

I'll write the code step by step and explain what I'm doing along the way. This should make the concepts much easier to understand.
Part 1: Creating a dummy LLM component
First, I want to create an LLM component in LangChain that AI engineers can use to interact with different LLMs.

Obviously, the component we're creating here won't be a production-ready implementation. It'll simply be a dummy component for demonstration purposes.

Let's create a class called FakeLLM.

For now, this class will have two methods.

1. Constructor

The constructor will simply print:
LLM Createdwhenever someone creates an instance of this class.

2. Predict method

As we discussed earlier, the LLM component has a predict() method.

This method accepts a prompt as input and generates a response based on that prompt.

Since we're not actually connecting to an LLM, we'll simulate its behaviour.

I'll create a list called response_list and add a few predefined responses:
- Delhi is the capital of India.
- IPL is a cricket league.
- AI stands for Artificial Intelligence.
Whenever someone calls the predict() method, we'll randomly select one response from this list and return it.

For that, we'll import Python's random module and use random.choice().

That's our simple dummy LLM class.

Remember, an actual LLM implementation won't look like this. We're only simulating its behaviour to understand the underlying concepts.

Let's create an object of FakeLLM.

As soon as we create the object, we get the message LLM Created.

Now let's call:
llm.predict("What is the capital of India?")The response might be:

IPL is a cricket league.

Obviously, we can't expect a logically correct answer because we're randomly selecting one of the three predefined responses.

If we execute the same code again, we might get a different response.

That's the basic idea behind our dummy LLM.

We've successfully created our first component.
Part 2: Creating a dummy Prompt Template component
Now let's create our second component: the Prompt Template.

We'll create another class called FakePromptTemplate.

This class will also have a constructor.

However, this time, the constructor will accept two parameters:
- template
- input_variables
We'll store these values inside the class using:
- self.template
- self.input_variables
Since this is a Prompt Template class, we'll also implement a format() method.

The format() method will accept a dictionary as input.

It will then use Python's string formatting functionality to generate the final prompt.

Let's test it.

Suppose I create a Prompt Template with the following template:
Write a poem about And the input variable is:
topicNow, if I call the format() method and pass the following dictionary:

# Chapter 8: Code Demo — Connecting Runnables and Building Larger Chains (Continued)
1. Executing the connected chain
Now, I’ll call chain.invoke() and pass the input dictionary to it. The length will be long, and the topic will be India.

As soon as I execute this, you can see that the input passes through both components, and I get the output from the final Runnable.

Here’s the interesting part: you can connect as many components as you want using this same approach.
2. Adding a String Output Parser
Let’s create another component called FakeStrOutputParser.

Its job is simple: extract the response string from the output and return it.

This component will also be a Runnable. It doesn't need any special constructor logic, but it must implement the invoke() method.

The method will receive some input data. Remember, the LLM returns its result as a dictionary, and we only need the value associated with the response key.

So, the parser will extract that value and return it.

Now, I'll create an object of FakeStrOutputParser and add it after the prompt template and LLM in our chain.

Let's invoke the chain.

Notice the difference? Instead of getting the entire dictionary, we're now getting just the response string.

Here's what happens internally:
1. The prompt template generates the final prompt.
2. That prompt is passed to the LLM.
3. The LLM generates a prediction and returns it as a dictionary.
4. The output parser extracts the response string from that dictionary and returns it.
I hope the flow is clear.

Using this approach, you can create chains of any length without writing separate custom functions for every combination of components.
3. Connecting two chains together
Now, let me show you something interesting.

So far, we've connected two or more Runnables to create a chain. But what if we want to connect two complete chains and create an even bigger chain?

Remember the fourth principle I explained earlier:
- Connecting multiple Runnables creates a chain.
- You can create multiple chains.
- Since every chain is itself a Runnable, you can connect those chains as well.
It's just like connecting LEGO blocks.

Let's build a simple application to understand this.

We'll create two chains:

Chain 1: Generate a joke
- It will receive a topic through a prompt template.
- The prompt will be sent to the LLM.
- The LLM will generate a joke about that topic.
The output of this chain will be the generated joke.

Chain 2: Explain the joke
- This chain will receive a joke as input.
- It will pass that joke to another prompt.
- The prompt will ask the LLM to explain the joke.
- The LLM will generate the explanation.
Finally, we'll connect these two chains to create one larger chain.
4. Building the two chains
We don't need to write anything new. We've already implemented all the required components.

First, we'll create two prompt templates.

The first prompt template will look something like:

Write a joke about {topic}

Its input variable will be topic.

The second prompt template will be:

Explain the following joke: {response}

Its input variable will be response.

Next, we need an LLM, which we'll create using our FakeLLM class.

We'll also need an output parser to extract the final result. For that, we'll use FakeStrOutputParser.

Now, let's create our first chain.

We'll use RunnableConnector and pass two components to it:
1. The first prompt template.
2. The LLM.
This completes Chain 1.

Let's invoke it and pass a topic.

Notice that the output is being generated. Obviously, this isn't an actual joke because we're using a dummy LLM. But you can understand how the real implementation would work: the LLM would generate a joke, and its output would be available under the response key.

Now, let's create Chain 2 in the same way.

Again, we'll use RunnableConnector, but this time we'll pass three components:
1. The second prompt template.
2. The LLM.
3. The output parser.
When we invoke Chain 2 and pass a joke as input, it will generate an explanation of that joke.
5. Combining both chains
However, we don't want to invoke these two chains manually, one after another.

Instead, we'll create a final chain using RunnableConnector and pass our existing chains to it:
1. Chain 1 — Joke generation.
2. Chain 2 — Joke explanation.
Now, we'll call invoke() on this final chain and pass the topic of the joke. Let's use cricket as an example.

And there we go! We get a single string as the final output.

Think of this as the final explanation of the joke.

Of course, the LLM isn't actually generating meaningful content right now because we've implemented a dummy model. But you should understand how powerful this concept is.

What did we accomplish?
- First, we created individual components.
- Then, we standardised those components using the Runnable interface.
- Finally, we used that common interface to connect multiple components and build chains of any length.
- We even connected multiple complete chains to create a larger workflow.
That's the core idea we've been discussing throughout this video.
# Chapter 9: How LangChain Implements Runnables Internally
I hope I've been able to explain the concept clearly.

This video has become quite long, probably around an hour. But I wanted to take you through the entire journey theoretically—what might have happened within the LangChain team, what problems they encountered, and what changes they made.

After that, I demonstrated the same concept by writing the code from scratch.

Honestly, there were a few more things I wanted to cover, but the video is already quite long. So, there will be a second part where I'll show you the actual Runnable classes available in LangChain.

For now, let me show you something interesting.

If you open LangChain's source code, you'll notice that its implementation follows a structure very similar to what we've just built.

Let's take the ChatOpenAI class, which we've been using throughout this discussion.

Think of ChatOpenAI as the equivalent of our FakeLLM class. Our dummy implementation was essentially an attempt to recreate the basic structure of this class.

If you look at its source code, you'll see the following inheritance hierarchy:
- ChatOpenAI inherits from BaseChatOpenAI.
- BaseChatOpenAI inherits from BaseChatModel.
- BaseChatModel inherits from BaseLanguageModel.
- BaseLanguageModel inherits from RunnableSerializable.
- RunnableSerializable inherits from Runnable.
And that final Runnable class is the abstract class we discussed earlier.

If you scroll through its source code, you'll eventually find an invoke() method.

Notice that this is an abstract method, just like the one we created. It doesn't contain an actual implementation.

Any class that inherits from this Runnable class must implement the invoke() method in its own implementation.

That's exactly what we did in our example.

So, LangChain has implemented the same fundamental idea within a much larger and more complex codebase. But the underlying concept remains the same as what we've just explored.

I genuinely hope this video has been useful.

I'm not entirely sure how the video turned out because I've been recording it bit by bit over the last 24 hours. I can only hope that I was able to explain everything at the depth I intended and that you now have a solid fundamental understanding of this library.

We'll explore Runnables in more detail in the next video.

If you liked this video, please give it a like. And if you haven't subscribed to the channel yet, please subscribe.

I'll see you in the next video. Bye!

# Chapter 1: Introduction
Hi everyone! My name is Nitesh, and welcome back to my YouTube channel.

We're continuing our LangChain playlist with this video. In the previous video, we covered Runnables. However, I couldn't cover as much as I had originally planned, so today's video will be Part 2 of the same topic.

We'll continue exploring Runnables, particularly some of the important Runnable Primitives that allow you to build almost any kind of chain.

Towards the end, I'll also explain LangChain Expression Language (LCEL) in a little more detail.

This is an important video because once you understand these concepts properly, building different types of chains will become much easier.

So, let's get started!

Before moving ahead, let's quickly recap the previous video, because today's topic is closely connected to it.
# Chapter 2: Recap
In the previous video, I explained the journey of LangChain and how it initially provided developers with all the essential components required to build LLM-based applications.

For example:
- Prompt Templates: Help you design and structure prompts.
- LLM components: Allow you to interact with different language models.
- Output Parsers: Help you process and extract useful information from an LLM's response.
- Retrievers: Help you retrieve relevant information.
LangChain provided several such components so AI engineers could combine them using a plug-and-play approach and build different kinds of LLM-based applications.

However, there was one major problem: these components weren't standardised.

Each component followed a different set of rules and exposed different methods for interacting with it.

For example:
- To work with a prompt template, you used format().
- To interact with an LLM, you used predict().
- To process an output using a parser, you used parse().
- To retrieve relevant documents, you used get_relevant_documents().
Since every component had its own method names and interface, connecting them wasn't straightforward. This made it difficult for AI engineers to build flexible workflows.

The LangChain team eventually identified this problem and decided to standardise all these components so they would follow a common set of rules.

One of the important changes was introducing a common method called invoke().

Now, instead of using different methods to interact with different components, you could use invoke() across them.

The underlying idea was simple: standardise all the components so they could connect seamlessly.

And what does connecting them mean?

When you connect one component to another, the output of the first component automatically becomes the input of the next component.

The technique used to achieve this standardisation was called Runnables.

Essentially, LangChain introduced an abstract class, and all these individual component classes inherited from it. Since they inherited the common abstract class, they had to implement the required methods, including invoke().

This made all the components follow a common interface.

And once they were standardised, developers could connect them in different ways and create highly flexible workflows.

We covered this entire concept in detail in the previous video, both theoretically and by implementing everything from scratch.

I hope you remember the key ideas. Now let's move on to today's topic.
# Chapter 3: Categories of Runnables
Before we start building chains, you need to understand the different categories of Runnables available in LangChain.

Broadly, we can divide them into two categories:
1. Task-Specific Runnables
2. Runnable Primitives
Let's understand them one by one.
1. Task-Specific Runnables
In simple terms, remember the LangChain components we discussed earlier: Prompt Templates, LLMs, Retrievers, and Output Parsers.

We converted these components into Runnables to standardise how we interact with them.

Each of these components has its own specific purpose.

For example:
- A Prompt Template helps us design prompts.
- An LLM component helps us interact with language models.
- A Retriever helps us retrieve relevant information.
- An Output Parser helps us process model responses.
These components were converted into Runnables while retaining their original functionality.

We call these Task-Specific Runnables.

In other words, these are the core LangChain components that have been converted into Runnables so they can be used in pipelines.

Why did we convert them into Runnables? So that we could connect them easily with one another.

For example, ChatOpenAI, which we've been using throughout this playlist, is both a LangChain component and a Task-Specific Runnable.

The same applies to Prompt Templates. They have their own functionality, but they can also be connected to other Runnables.

We'll explore Retrievers later in the playlist. They are also components that can be used as Runnables.

That's what Task-Specific Runnables are.
2. Runnable Primitives
Now let's discuss the second category, which is a little more interesting.

Runnable Primitives are Runnables that help us connect other Task-Specific Runnables and build complex AI workflows.

Here's a more formal definition:

They are the fundamental building blocks used to structure execution logic in AI workflows. They help orchestrate how different Runnables interact—whether sequentially, in parallel, conditionally, and so on.

If that sounds a little confusing, don't worry. Let's connect it to the example from our previous video.

In the previous video, we created a few components from scratch:
- A fake LLM component.
- A fake Prompt Template.
- A fake String Output Parser.
We converted all of them into Runnables.

These are Task-Specific Runnables because each one has its own purpose.

Later in that video, I created another Runnable called RunnableConnector.

What was its purpose?

It allowed us to connect multiple Task-Specific Runnables sequentially. We could pass any number of Runnables to it, and it would connect them in a sequence.

That RunnableConnector was essentially performing the role of a Runnable Primitive.

LangChain provides built-in implementations for these primitives, so we don't have to build them ourselves.

Today, we'll explore the five important Runnable Primitives:
- RunnableSequence
- RunnableParallel
- RunnablePassthrough
- RunnableLambda
- RunnableBranch
I'll first explain the purpose of each primitive and why it's useful. Then we'll implement practical examples in code so you can understand how to use them in your own applications.

That's the goal for today's video.
# Chapter 4: RunnableSequence
The first Runnable Primitive we're going to explore is RunnableSequence.

This is one of the most important primitives because it allows you to connect two or more Runnables sequentially.

Suppose you have two Runnables, R1 and R2.

Let's say:
- R1 is a Prompt Template Runnable.
- R2 is an LLM Runnable.
If you want to connect them sequentially, you can use RunnableSequence.

Once you connect them, they become a chain. The output of the first Runnable automatically becomes the input of the second Runnable.

There's no restriction on how many Runnables you can connect this way. You can connect as many as you need using RunnableSequence.

This might sound familiar because we actually built something similar in the previous video.

Remember the RunnableConnector class we created ourselves? It performed exactly this task: connecting multiple Runnables sequentially.

LangChain provides the same functionality as a built-in class called RunnableSequence.

Since it's already available, you don't need to write your own implementation.
Building a simple joke-generation application
Let's create a simple application that generates a joke using a prompt and displays it to the user.

I'll switch to VS Code.

First, let's import the required components:
- ChatOpenAI from langchain_openai
- PromptTemplate from langchain_core.prompts
- StrOutputParser from langchain_core.output_parsers
- load_dotenv from dotenv
- RunnableSequence from langchain_core.runnables
We'll also call load_dotenv() to load our environment variables.

Now, we need to create three components.

First: The Prompt Template

We'll use PromptTemplate to create a template that says:

Write a joke about {topic}

The only input variable required is topic.

Second: The Model

Next, we'll create an instance of ChatOpenAI.

Third: The Output Parser

Finally, we'll create an instance of StrOutputParser.

Now we have all three Runnables.

Let's connect them using RunnableSequence.

All we need to do is pass the Runnables in the order in which we want them to execute.

Our desired flow is:
1. The Prompt Template sends its output to the model.
2. The model sends its output to the parser.
3. The parser produces the final result.
That's it!

Now we can invoke the chain and pass a topic. Let's use AI.

I'll print the result, run the code, and you can see that it works.

See how easy that was?
Building a longer sequential chain
Let's extend this example.

Suppose we don't just want to generate a joke. We also want to explain that joke.

We'll create another prompt template, which I'll call prompt2.

Its template will be:

Explain the following joke: {text}

The input variable here will be text.

Now, let's understand the complete flow:
1. The first prompt generates the joke prompt.
2. The model generates the joke.
3. The parser extracts the joke as text.
4. That text is passed to the second prompt.
5. The second prompt is sent to the model.
6. Finally, the parser extracts the explanation.
So, we're connecting six steps in a sequence.

Let's run the code.

You can see the generated joke and its explanation. The final output displayed is the explanation because that's the last step in our chain.

And that's how RunnableSequence works.
# Chapter 5: RunnableParallel
The next Runnable Primitive is RunnableParallel.

Just as RunnableSequence helps us create sequential chains, RunnableParallel helps us execute multiple Runnables in parallel.

Let's understand this with an example.

Suppose a user gives us a topic. Let's say the topic is AI.

We want to build an application that sends this topic to two different LLM workflows:
- LLM 1 generates a tweet about the topic.
- LLM 2 generates a LinkedIn post about the topic.
The idea is that each model could be optimised for a different platform. One might be better at generating content suited to X (formerly Twitter), while the other might be better at generating LinkedIn posts.

Finally, we'll get both outputs:
- The tweet as a string.
- The LinkedIn post as a string.
We can then use those outputs separately—for example, to publish the tweet on X and the other post on LinkedIn.

We can build this workflow easily using RunnableParallel.

There are a few important things to remember:
- Multiple Runnables execute independently and in parallel.
- Each Runnable receives the same input.
- Each Runnable processes that input separately.
- The final outputs are collected into a dictionary.
For example, both workflows receive the topic AI. One generates a tweet, while the other generates a LinkedIn post. Their results are returned together in a dictionary.

That's exactly what RunnableParallel does.
Code implementation
Let's implement this.

I've created a new file and imported the required components. Notice that this time, we're importing both RunnableSequence and RunnableParallel.

We'll build the same application with two independent workflows: one for generating a tweet and another for generating a LinkedIn post.

First, we need two prompt templates.

Prompt 1:

Generate a tweet about {topic}

Its input variable will be topic.

Prompt 2:

Generate a LinkedIn post about {topic}

Its input variable will also be topic.

We'll then create our model and output parser.

Now, let's create the first sequential chain.

For the tweet-generation workflow, we'll use RunnableSequence and connect three components:
1. Prompt 1.
2. The model.
3. The output parser.
The prompt is sent to the model, and the model's output is passed through the parser.

Next, we'll create the second sequential chain for LinkedIn.

We'll connect:
1. Prompt 2.
2. The model.
3. The output parser.
This gives us two separate sequential chains.

Remember, a RunnableSequence is itself a Runnable. That means we can pass these two chains into another Runnable.

Now, let's create the parallel chain using RunnableParallel.

We'll pass a dictionary containing two entries:
- tweet: The first sequential chain.
- linkedin: The second sequential chain.
The dictionary keys determine how we'll identify the outputs.

When we invoke the parallel chain and pass AI as the topic, both sequential chains receive the same input and execute independently.

Let's store the result and print it.

You can see the output dictionary. It contains two keys:
- tweet, containing the generated tweet.
- linkedin, containing the generated LinkedIn post.
We can also extract each value separately.

For example, we can access the tweet using the tweet key and the LinkedIn post using the linkedin key.

And that's how RunnableParallel works.

We've already seen this concept while discussing chains, but since we're covering all the Runnable Primitives, I wanted to explain it again.
# Chapter 6: RunnablePassthrough
The next Runnable Primitive is RunnablePassthrough.

The name itself gives you a good idea of what it does.

It's a special Runnable that returns exactly the same input it receives. It doesn't modify the input or perform any additional processing.

For example:
- If you pass the number 2, it returns 2.
- If you pass a dictionary, it returns that same dictionary unchanged.
Now, you might be wondering: why would we need a Runnable that simply returns the input without doing anything?

It may seem unnecessary, but RunnablePassthrough is useful in certain situations.

Let's look at an example.
Why do we need RunnablePassthrough?
A little earlier, when we built the joke-generation application, we created a sequential chain.

The workflow was:
1. Ask the user for a topic.
2. Generate a joke about that topic.
3. Send the joke to the LLM again.
4. Generate an explanation of the joke.
When we executed that chain, the final output only contained the explanation. The original joke wasn't displayed.

Why?

Because the last step in our sequential chain was responsible for generating and returning the explanation. So, naturally, only the explanation appeared in the final output.

But what if our requirement is to display both the joke and its explanation?

That's where RunnablePassthrough becomes useful.
Understanding the workflow
First, we'll create a sequential chain called joke_generator.

It will contain three components:
1. A prompt template that generates the joke prompt.
2. The LLM that generates the joke.
3. An output parser that extracts the joke.
At the end of this chain, we have the generated joke.

Now, we'll create a parallel chain.

This parallel chain will have two paths.

Path 1: Generate the explanation

We'll create another sequential chain containing:
1. A second prompt template that asks the model to explain the joke.
2. The LLM.
3. The output parser.
This path generates the explanation of the joke.

Path 2: Preserve the original joke

Here, we'll simply use RunnablePassthrough.

It won't do anything to the joke. It will pass the joke through unchanged.

Here's how the complete workflow operates:
1. The user provides a topic.
2. The first prompt is generated and sent to the LLM.
3. The LLM generates a joke.
4. The joke is passed to both paths of the parallel chain.
5. The first path generates an explanation of the joke.
6. The second path passes the original joke through unchanged.
As a result, we get both outputs:
- The original joke.
- Its explanation.
This is one of the situations where RunnablePassthrough is useful.
Code demonstration
Let's implement the same example in code.

First, I'll reuse some of the code we've already written rather than creating everything again.

We'll need these imports:
- RunnableSequence
- RunnableParallel
- RunnablePassthrough
I'll also call load_dotenv().

Before building the complete application, let's quickly verify how RunnablePassthrough works.

I'll create an object of RunnablePassthrough and call its invoke() method, passing the number 2.

Let's print the returned value.

As expected, we get 2 back.

Now, let's pass a dictionary containing a name, such as {"name": "Nitesh"}.

Again, the same dictionary is returned without any changes.

This confirms that RunnablePassthrough simply forwards its input as it is.

Now that we understand its behaviour, let's improve our earlier application.

We'll create the joke-generation chain using the prompt, model, and parser. Then we'll create the parallel chain with two entries:
- One entry will contain the explanation-generation chain.
- The other will contain RunnablePassthrough.
When we invoke the complete workflow, the generated joke will be passed to both paths.

The first path will generate the explanation, while the second path will preserve the original joke.

The result will be a dictionary containing both values.

We can then extract the joke and its explanation separately.

And that's how you use RunnablePassthrough.
Completing the RunnablePassthrough implementation
Let's now build the complete application.

We already have the first prompt for generating the joke, the model, the parser, and the second prompt for explaining the joke.

First, we'll create the joke_generation_chain using RunnableSequence. We'll pass three components:
1. The first prompt template.
2. The model.
3. The output parser.
That completes our joke-generation chain.

Next, we'll create the parallel chain using RunnableParallel.

Inside its dictionary, we'll define two paths:
- joke: This will use RunnablePassthrough.
- explanation: This will use another RunnableSequence containing the second prompt, model, and parser.
Now, we need to connect the joke-generation chain to this parallel chain.

We'll use another RunnableSequence to connect them:
1. The joke-generation chain.
2. The parallel chain.
This gives us our final chain.

Let's invoke it and pass a topic. For example, cricket.

I'll print the result.

As you can see, we now get a dictionary containing two separate entries. One contains the joke, and the other contains its explanation.

We can extract either value independently from the dictionary.

And that's how you use RunnablePassthrough.
# Chapter 7: RunnableLambda
The next Runnable Primitive is RunnableLambda.

This is a very useful primitive because it allows you to convert any normal Python function into a Runnable.

Once a Python function becomes a Runnable, you can connect it with other Runnables and make it part of a chain.

Let's understand why this is useful with a practical example.
Why do we need RunnableLambda?
Suppose you're working on an application that retrieves customer reviews from your company's database and sends them to an LLM.

The LLM's job is to analyse each review and determine its sentiment.

However, you've noticed that the customer reviews stored in your database aren't very clean.

They contain different kinds of unwanted content, such as:
- HTML tags.
- Punctuation.
- Smileys and emojis.
- Other unnecessary characters or formatting.
Because of this, the LLM isn't performing as well as expected.

Ideally, you should clean the data before sending it to the model.

So, what can you do?

You can create a Python function responsible for preprocessing the text.

Inside this function, you can perform several preprocessing operations, such as:
- Converting text to lowercase.
- Removing punctuation.
- Performing lemmatization.
- Applying any other NLP preprocessing techniques you need.
Now, using RunnableLambda, you can convert this normal Python function into a Runnable.

Once converted, its output can be connected directly to the LLM Runnable, which can then be connected to an Output Parser.

This means your preprocessing function automatically becomes part of the overall workflow.

The important point is that it's no longer just an ordinary Python function. It has become a Runnable, so it can participate in a chain like the other LangChain components.

In simple terms, RunnableLambda lets you convert any Python function into a Runnable so you can include your custom logic in a LangChain workflow.
Practical example: Counting words in a joke
Let's continue with our earlier joke-generation example.

We'll ask the user for a topic and generate a joke using an LLM.

But this time, when displaying the joke, we want to show something extra: the total number of words in the joke.

We don't want to ask the LLM to calculate the word count because language models aren't particularly reliable at this kind of exact counting task.

Instead, we'll calculate it using Python.

Here's the workflow we'll build:
1. Create a prompt.
2. Send the prompt to the LLM.
3. Receive the model's output through a String Output Parser.
4. Create a parallel chain with two paths:
   - The first path uses RunnablePassthrough to preserve and return the joke.
   - The second path uses RunnableLambda to count the words in the joke.
5. Combine both outputs and display the result.
So, the first part is a sequential chain, and the second part is a parallel chain containing RunnablePassthrough and RunnableLambda.
Understanding RunnableLambda with a simple function
Before building the complete application, let's quickly see how RunnableLambda works.

I'll import RunnableLambda from langchain_core.runnables.

Now, let's create a Python function called word_counter.

This function will accept a text string and return the number of words in it.

We can calculate the word count using:
def word_counter(text):
    return len(text.split())


The split() method divides the text into a list of words, and len() returns the number of items in that list.

So, this is our normal Python function.

Now, let's convert it into a Runnable.

We'll create a variable called runnable_word_counter and assign it a RunnableLambda object, passing our word_counter function to it.

That's it! Our normal Python function has now become a Runnable.

Since it's a Runnable, it also supports the invoke() method.

Let's invoke it and pass a sample string.

I'll print the result.

You can see that the answer is 5.

I hope you understand how RunnableLambda works.
Building the complete application
Now let's build the application that displays both the joke and its word count.

I'll reuse the earlier code and add the required imports:
- RunnableLambda
- RunnablePassthrough
- RunnableParallel
We'll create our prompt template:

Write a joke about {topic}

Then we'll create the model and output parser.

First, we'll build the joke-generation chain using RunnableSequence, connecting:
1. The prompt.
2. The model.
3. The parser.
Next, we'll create our parallel chain using RunnableParallel.

It will contain two paths:
- joke: A RunnablePassthrough that returns the joke unchanged.
- word_count: A RunnableLambda that calculates the number of words.
For the word-count function, we can define a regular Python function:
def word_count(text):
    return len(text.split())


Then pass it to RunnableLambda.

There's another way to do this. Instead of defining a separate function, we can directly pass a lambda expression:
lambda x: len(x.split())


Both approaches produce the same result.

The primitive is called RunnableLambda because you can pass a Python function or a lambda function to it.

The lambda expression is a little more concise, but I'll continue with the regular function for this demonstration.

Now, let's create our final chain.

We'll use RunnableSequence to connect:
1. The joke-generation chain.
2. The parallel chain.
Finally, we'll invoke the chain and pass AI as the topic.

Let's print the result.

You can see that we now have two values: the generated joke and its word count.

We can also format the output more neatly.

For example, we can store the result in a variable and create a formatted string containing both the joke and the word count.

Then we can print that final string.

And there we go! The output is displayed in a much cleaner format.

I hope you now understand how RunnableLambda works.

It's a powerful feature. Whenever you need to include some custom Python logic in a workflow, you can use RunnableLambda to make that logic part of your chain.
# Chapter 8: RunnableBranch
The final Runnable Primitive we're going to explore is RunnableBranch.

We also discussed this concept in one of the earlier videos on Chains. As I mentioned there, RunnableBranch is used to create conditional chains.

You can think of it as the equivalent of an if-else statement in the LangChain ecosystem.
Why do we need RunnableBranch?
Suppose your application receives emails or messages from customers.

These messages could belong to different categories:
- Feedback or general queries.
- Complaints.
- Refund requests.
You want to process each type of message differently.

For example:
- If it's a complaint, you want to forward it to the customer support team.
- If it's a refund request, you want to trigger the appropriate operation in your database.
- If it's a general query, you want your chatbot to respond to it.
As you can see, the action you perform depends on the content of the email.

How can we build such a workflow?

First, we'll receive the customer's email and pass it to a prompt template.

The prompt will instruct the LLM to analyse the email and classify it into one of the following categories:
- Complaint.
- Refund request.
- General query.
The LLM will return the appropriate category.

Now, we'll introduce a RunnableBranch with three possible paths:
1. A branch for handling complaints.
2. A branch for handling refund requests.
3. A branch for handling general queries.
Depending on the category identified by the LLM, the corresponding branch will execute.

That's the basic idea.

Whenever you have conditional logic in your application—where the next operation depends on whether a particular condition is satisfied—you can use RunnableBranch.
Practical example: Generate a report and summarise it if necessary
Let's build a small example to understand this better.

We'll ask the user for a topic and use an LLM to generate a report about it.

After generating the report, we'll parse the output and check its word count.

Our requirement is:
- If the report contains more than 500 words, we'll send it back to the LLM and ask it to summarise the content.
- If the report contains fewer than 500 words, we'll display it as it is.
In other words, we'll make another LLM call only when the generated report exceeds our word limit.

Let's implement this.
Step 1: Create the prompt templates
I've created a new file and imported all the required components.

First, we'll create a prompt template for generating the report.

The template will be:

Write a detailed report on {topic}

The input variable will be topic.

Next, we'll create another prompt template for summarisation.

Its template will be:

Summarize the following text: {text}

The input variable will be text.

So, we now have two prompt templates:
- One for generating the report.
- Another for summarising it.
We'll also create our model using ChatOpenAI and our parser using StrOutputParser.
Step 2: Create the report-generation chain
First, we'll create the sequential chain responsible for generating the report.

Let's call it report_generation_chain.

We'll use RunnableSequence and connect three components:
1. The first prompt template.
2. The model.
3. The output parser.
This completes our report-generation chain.
Step 3: Create the conditional branch
Now comes the important part.

We'll create another chain called branch_chain using RunnableBranch.

Let's understand its syntax.

Inside RunnableBranch, we provide a sequence of condition-and-Runnable pairs. Each pair contains two things:
1. A condition that needs to be evaluated.
2. A Runnable that should execute if that condition is true.
After all the conditional branches, we provide a default Runnable. This acts like the else condition.

In our example, we only need two possible outcomes:
- If the report exceeds 500 words, summarise it.
- Otherwise, return the original report unchanged.
So, our first condition will check whether the report contains more than 500 words.

We can write this condition using a lambda function:
lambda x: len(x.split()) > 500


Let's understand what x represents.

The input x is the output received from our parser—in this case, the complete report.

We split that string into a list of words and calculate the length of the list.

If the word count is greater than 500, the condition returns True, and the summarisation chain is triggered.

The Runnable associated with this condition will be another RunnableSequence containing:
1. The second prompt template.
2. The model.
3. The output parser.
This chain will summarise the original report.

Now, what happens if the report contains fewer than 500 words?

That's where the default branch comes in.

For the default behaviour, we'll use RunnablePassthrough.

It will simply forward the report without changing anything.

So, our RunnableBranch now has the following behaviour:
- If the report contains more than 500 words: Execute the summarisation chain.
- Otherwise: Pass the original report through unchanged.
That's our conditional branch.
Step 4: Create the final chain
Now we need to connect the report-generation chain with our branch chain.

We'll create another RunnableSequence containing:
1. report_generation_chain
2. branch_chain
This becomes our final workflow.

First, the report is generated. Then the branch checks its word count and decides whether summarisation is necessary.

Let's invoke the final chain and pass a topic.

For this example, let's use Russia vs Ukraine.

I'll print whatever output we receive.
Step 5: Test the conditional behaviour
Let's run the code.

You can see that the generated report contains fewer than 500 words.

Therefore, the original report is printed exactly as it is.

The if condition wasn't triggered. Instead, the default else behaviour was executed.

Now, let's change the word limit from 500 to 300.

We'll run the code again.

This time, the if condition is triggered because the generated report contains more than 300 words.

As a result, the report is passed to the summarisation chain, and the summarised version is displayed.

So, I hope you now understand how RunnableBranch works.

It allows you to introduce conditional logic into your LangChain workflows without having to manually manage every possible execution path.
# Chapter 9: LangChain Expression Language (LCEL)
Now, there's one more concept we need to discuss: LCEL, which stands for LangChain Expression Language.

Let's look back at the five Runnable Primitives we've covered:
1. RunnableSequence
2. RunnableParallel
3. RunnablePassthrough
4. RunnableLambda
5. RunnableBranch
If I asked you which of these primitives you think you'll use most frequently, the answer would probably be RunnableSequence.

Why?

Because we've used RunnableSequence in almost every example:
- We used it to create sequential chains.
- We used it inside our parallel workflows.
- We used it while working with RunnablePassthrough.
- We used it with RunnableLambda.
- We also used it to connect the report-generation chain with RunnableBranch.
The LangChain developers noticed this as well.

Creating sequential chains using RunnableSequence is such a common operation that developers would have to write this syntax repeatedly.

For example, you might create a RunnableSequence instance and pass Runnables such as R1, R2, and R3 into it.

The LangChain team thought there should be a simpler and more readable way to define these sequential chains.

Instead of writing something like this:
RunnableSequence(R1, R2, R3)


What if we could simply write:
R1 | R2 | R3


Wouldn't that be much cleaner?

This is a more declarative way of defining sequential chains.

So, LangChain introduced this syntax into its codebase.

Going forward, you can use the pipe operator (|) to connect Runnables sequentially.

This approach is called LangChain Expression Language (LCEL).

In simple terms, LCEL provides a declarative way to define chains using a much cleaner syntax.
Is LCEL limited to RunnableSequence?
At the moment, the pipe operator primarily provides this shorthand for creating sequential chains.

However, there's a possibility that future versions of LangChain may introduce similar declarative syntax for other Runnable Primitives.

For example, currently, when creating parallel chains, we use RunnableParallel and pass a dictionary containing the different Runnables.

Perhaps a future version could introduce something like:
R1 & R2


where the & operator might represent parallel execution.

Similarly, we might eventually see simpler declarative syntax for conditional branches.

The idea is that LCEL could evolve to support more Runnable Primitives through convenient expressions.

At present, however, the pipe operator is primarily used for sequential chains.
Demonstrating LCEL in code
Let's quickly verify this with the code we wrote earlier for RunnableBranch.

Instead of explicitly creating a RunnableSequence, we can use the pipe operator to connect the Runnables.

For example:
chain = prompt | model | parser


This creates the same sequential chain.

We can use the same syntax in our earlier workflow as well.

Let's run the code.

You can see that we're getting the expected output.

This confirms that the pipe-based syntax works.

So, going forward, instead of explicitly calling RunnableSequence every time we want to create a sequential chain, we'll use the LCEL expression.

It's cleaner and easier to read.
# Chapter 10: Conclusion
And with that, I'll conclude today's video.

We've covered Chains, Runnables, Runnable Primitives, and LCEL in considerable detail.

Going forward, we'll gradually move towards building RAG applications.

I hope you enjoyed the video and found it useful.

If you did, please give it a like. And if you haven't subscribed to the channel yet, please subscribe.

I'll see you in the next video. Bye!