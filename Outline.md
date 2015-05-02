## Outline ##

### Chapter 1 - The Basics ###

- Introduction
	- In this chapter, we'll learn the basics of how to use the HSM library to implement simple state machines.
	- We'll only see flat state machines, not hierarchical just yet
- The Simplest State Machine
- States and Transitions
- Improving Readability
- State OnEnter/OnExit
	- OnEnter/OnExit vs Constructor/Destructor
	
- ProcessStateTransitions
	- stateMachine.ProcessStateTransitions() will call GetTransition on the current state and process the returned transition until there are no more state changes.
	- example: call ProcessStateTransitions(), change a variable, call ProcessStateTransitions() again
	- realtime (e.g. games): call ProcessStateTransitions() every frame (state of world may change each frame)
	- event-based (e.g. UI): on event, change state and call ProcessStateTransitions()
	- note: this function's job is to return a transition, not to execute state-specific logic. In other words, there
	should be no side-effects (variable changes) in running this function. Instead, use the Update function (covered next).
	
- UpdateStates
	- right now, we know that a state can perform an action in OnEnter/OnExit
	- sometimes you want your states to do something while they're the current state, say every frame in a game
	- for this, there's UpdateStates which simply calls Update on the current state
	- should be called right after ProcessStateTransitions so that only the current valid state runs its update logic
	- example
	
- Ownership
	- StateMachine instance may optionally have an owner
	- typically, owner is the instance of the class that aggregates the StateMachine instance
	- States derive from hsm::StateWithOwner<OwnerType> instead of hsm::State
	- Advantage: access (public) members from Owner
		- 'friend struct States' trick to access private members of Owner
		
- Storing Data
	- As we saw, you can store data on the Owner. This data persists across state changes.
	- You can also store data in states, which only lasts as long as the state does.
	
### Chapter 2 - The H in HSM ###

- Why hierarchical?
	- being in many (dependent) states at the same time
	- analogy: classes -> "is a" (noun/object) while states -> "is doing" (verb/action)
	- you can be doing many things at the same time: being alive + platforming + jumping

- 'outer' vs 'inner' states
- Inner transition
	- example
- InnerEntry transition
	- example

- ProcessStateTransitions Revisited
	- the StateMachine class manages a stack of states
		- this is what makes it hierarchical
		- explicit: you can query the state stack
		- implicit: state stack is modified only via transitions
	- the algorithm
	
	
- UpdateStates Revisited
	- calls Update on states from outermost to innermost
	
- State stack queries
  - IsInState, IsInInnerState, etc.

	
### Chapter 3 - Advanced Topics ###

- Storing data for a subset of states (main outer for inners)
- Restarting states
	- sibling transition to self
- StateArgs
- Reusable states
- Parallel HSMs
	- single HSM solves problem of being in many interdependent states
	- but what about being in many independent, but related, states at the same time?
- Deferred transitions
	- storing Transitions to later return them in GetTransition
- RTTI
- StateArgs
- StateValue


	

## To Do ##

- Instead of using std::string and std::stack directly, write wrappers around these types and have HSM use these wrappers. This will make it easier for clients to wrap their own types, using these wrappers as templates. 

- Bring C# version up to par and push to Github
