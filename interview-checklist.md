# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.



Module 1:

1. Walk me through your architecture. Why this many parts?
Answer:
My application follows a frontend-backend architecture. The frontend provides the chat interface, while the backend handles user requests and communicates with the Gemini API through a separate LLM client.

2. What happens when the model's API fails or limits you?
Answer:

I implemented retry logic using exponential backoff to handle temporary API failures. The application makes a maximum of 3 attempts, with increasing waiting times of 1, 2 and 4 seconds. If all attempts fail, it returns a friendly error message instead of crashing.

3. What data goes to the model, and should it?
Answer:

The application sends the user's question and the necessary context to the Gemini API to generate a response. I store the API key securely in the .env file and exclude it from Git using .gitignore. During development, I use made-up/sample data instead of real employee information to protect privacy.


6. Which data structure or algorithm does your system rely on, and why?
Answer:
Module 1 uses exponential backoff, an algorithmic strategy for retrying failed API requests. The waiting time increases exponentially, such as 1, 2 and 4 seconds. This gives the external API time to recover instead of continuously sending requests.




Module 2:

1. How do you know the AI's answer is right?
Answer: I have used RAG to make AI's answer more reliable . before generating ans system searches the finance handbook and retrieves the relevant rules which AI uses as its source. i also used found_rule_ids() function to ensure that the AI can cite only rule IDs actually returned by the search, preventing fabricated citations 


2. Which data structure or algorithm does your system rely on, and why?
Answer: This module uses vector similarity search and Top K algorithm.
the handbook rules are converted into embedding and stored in chroma Db
When a user asks a question, the system compares its embedding with the stored rule vectors using cosine distance and retrieves the most relevant rules.


3. 	What did you build, and how did you work?
Answer : I built a handbook-based intelligent search system for FinnacleDesk. I implemented the logic to split the finance handbook into 12 individual rule passages, generate embeddings, search the ChromaDB collection, and retrieve the most relevant rules for a user question.
I worked mainly on handbook_search.py, implementing split_into_rules(), search(), and found_rule_ids(). 

MODULE 3 A:

1. Walk me through your architecture. Why this many parts?
Answer: The architechture has three part
first part is chat page in which http post with employee_id .
The request goes to main server which has main.py and handler.py files .
The main server opens mcp session and passes asker id .
The mcp server converts the request in JSON format and request is filter by asker id and csv file is read and then expense claim is given .
we have seperate MCP server for process isolation , tool usability and standard protocol.

2. What data goes to the model, and should it?
Answer:
the model sees 
a. tool name here its is get_my_expense_claims 
b. tool description : it explain what tool has to return and that if 
c. tool input schema
d. tool output - json list of claims 

the model should not see asker id and meta data.. 
asker id and meta data is for tool and not model
and yes the model should be able to see tools ouytput as it neeed to answer question given by user.
yes it should be able to see the description 

3. Made-up data only; keys in .env; the asker never taken from the message
Answer:

Answer:
Use only made up employee and expense data.
Keep all API keys in .env (gitignored).
The asker_id must come exclusively from trusted request metadata 
(ctx.request_context.meta), never from the AI model's message or tool arguments.



4. What did you build, and how did you work?

Answer: 
i have worked using G.U.I.D.E method 
started with the existing code then Kiro asked me 6 qs for reuirements 
which included edge cases encoding emty results sorting ties etc.
then executing plan was made : it listed the what will change and what will remnain same .Then code generation plan was made whcih include all codes then testing was done and code review and then interview questions.


MODULE 3B:

1. Walk me through your architecture. Why this many parts?
our architechture follows agent based modular architechture.
in this modeule we have 3 layers 
Layer 1: guard - Stop unauthorized questions before they cost money.
Layer 2: agent Loop - it is implemented in agent.py using labggraph and states.the agent has 2 main nodes tool node and 
Layer 3: handler - manages accepts the requests starts the communication.recieves the user message , checks the employee,guard the request

2. What is the agent not allowed to do, and how is that enforced?
a. Cannot access another employee's data
b. Cannot make more than 4 AI calls per message
c. Cannot change state in the routing edge


3. Which data structure or algorithm does your system rely on, and why?
Answer :
My system mainly relies on a Python list to maintain the conversation history and a bounded model-tool loop implemented using LangGraph.

The conversation is stored as a list of Gemini Content objects. Whenever the user sends a message, the model makes a tool call, or a tool returns a result, the corresponding item is appended to this list.

Answer:
I use a list because Gemini needs the conversation in the correct chronological order, including user messages, model function calls, and tool responses.
For the algorithm, I use a model-tool loop. First, Gemini decides whether it needs a tool or can answer directly. If it requests a tool, the tool node executes it and sends the result back to the model. This continues until the model generates a final answer or the maximum limit of four AI calls is reached.

4. What did you build, and how did you work?

Answer:
In this module i have built 2 functions 
refusal_for() in guard.py:
It uses regular expressions to detect employee IDs like E012 in the user's message.
It  compares the detected ID with the asker's ID.
If the user asks for another employee's claims, it returns a refusal.

Second, answer() in agent.py:
It fetches the available tools from the MCP server.
It creates a LangGraph StateGraph with two nodes: model_step and tool_step.
The model decides whether to call a tool or generate a final answer.
The tool node executes the requested tool and sends its result back to the model.
A routing edge controls the loop and stops it after the final answer or four AI calls.
I followed the G.U.I.D.E. workflow. First, I understood the existing code and clarified requirements. Then I created the requirements document, execution plan, and code-generation plan. After that, I implemented the two functions and tested them using the provided test suite


MODULE 4:
1. What is the agent not allowed to do, and how is that enforced?	
Answer:
The Agent is not allowd to make the financial decisions like approve or reject it can only read reciept using gemini claim.  So even if someone tries to do code injection he/she wont able to do.
the decision is eforced using 3 python rules
FIN-001, FIN-003, FIN-008
The final decision is independent of AI



2. Which data structure or algorithm does your system rely on, and why?

Answer:
The main data structure i have used is python tuples
i have normalized the vector using .strip().lower() so difference it wont fail the duplicate check
i have used python sets so that it wont take O(n) time instead it will complate it in O(1)



3. What does one answer cost, and how slow is it?

Answer:
The main cost comes from the Gemini API call used to extract information from the receipt.

The Python rule-checking function does not require an API call, so it has no additional AI token cost.

Its execution is very fast. Duplicate lookup takes O(1) average time after building the set in O(n) time.

The exact cost and response time depend on Gemini usage, receipt size, network latency and API pricing. I would measure actual latency and token usage rather than claim an unmeasured number.



4. What did you build, and how did you work?

Answer:
I implemented decide_claim() in claim_rules.py using plain Python.
i have followed the G.U.I.D.E. workflow: first inspected the existing files, documented questions and assumptions, understood the requirements, and then implemented the three financial policy checks.
i kept the function pure, meaning it doesn't call AI, access files, query the database or check the system clock. All required information is passed through arguments.
finally, I tested the implementation using the provided Module 4 tests, the complete test suite, the receipt-filing workflow and the project checker
