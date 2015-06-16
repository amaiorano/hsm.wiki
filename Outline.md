## Outline ##

### Chapter 1 - Getting Started ###

- **(DONE)** - About HSM
- **(DONE)** - Benefits of HSM
- **(DONE)** - License
- **(DONE)** - Installation
  - Build Environment
  - Configuration
- **(DONE)** - Tools
  - plotHsm

### Chapter 2 - The Basics ###

- **(DONE)** Introduction
  - In this chapter, we'll learn the basics of how to use the HSM library to implement simple state machines.
  - We'll only see flat state machines, not hierarchical just yet
  
- **(DONE)** The Simplest State Machine

- **(DONE)** States and Transitions

- **(DONE)** Improving Readability
  - nesting states in a struct

- **(DONE)** State OnEnter/OnExit
  - OnEnter/OnExit vs Constructor/Destructor
  
- **(DONE)** ProcessStateTransitions
  - stateMachine.ProcessStateTransitions() will call GetTransition on the current state and process the returned transition until there are no more state changes.
  - example: call ProcessStateTransitions(), change a variable, call ProcessStateTransitions() again
  - realtime (e.g. games): call ProcessStateTransitions() every frame (state of world may change each frame)
  - event-based (e.g. UI): on event, change state and call ProcessStateTransitions()
  - note: this function's job is to return a transition, not to execute state-specific logic. In other words, there
  should be no side-effects (variable changes) in running this function. Instead, use the Update function (covered next).
  
- **(DONE)** UpdateStates
  - right now, we know that a state can perform an action in OnEnter/OnExit
  - sometimes you want your states to do something while they're the current state, say every frame in a game
  - for this, there's UpdateStates which simply calls Update on the current state
  - should be called right after ProcessStateTransitions so that only the current valid state runs its update logic
  - example
  - is only a convenience
  - configurable parameter list
  
- **(DONE)** Ownership
  - StateMachine instance may optionally have an owner
  - typically, owner is the instance of the class that aggregates the StateMachine instance
  - States derive from hsm::StateWithOwner<OwnerType> instead of hsm::State
  - Advantage: access (public) members from Owner
    - 'friend struct States' trick to access private members of Owner
    
- **(DONE)** Storing Data
  - As we saw, you can store data on the Owner. This data persists across state changes.
  - You can also store data in states, which only lasts as long as the state does.
  
- Summary
  

### Chapter 3 - The H in HSM ###

- **(DONE)** Introduction

- **(DONE)** Why Use Hierarchical State Machines?

- **(DONE)** Drawing HSMs
  
- **(DONE)** Inner and Outer States

- **(DONE)** The State Stack

- **(DONE)** InnerEntry Transitions
  - example

- **(DONE)** Inner Transitions
  - example
  - don't do it :)

- **(DONE)** State Stack Queries
  - IsInState, IsInInnerState, etc.
  
- **(DONE)** ProcessStateTransitions Revisited
  - the StateMachine class manages a stack of states
    - this is what makes it hierarchical
    - explicit: you can query the state stack
    - implicit: state stack is modified only via transitions
    - the algorithm

- **(DONE)** UpdateStates Revisited
  - calls Update on states from outermost to innermost

- Summary


### Chapter 4 - Advanced Techniques ###

**(DONE)** - Introduction

**(DONE)** - StateValue
  
**(DONE)** - StateArgs

- Storing data for a subset of states (main outer for inners)
  - Should we use a new term to name this set of states? Like 'cluster'? e.g. the "Fighting cluster". Then we could say "The cluster's name is the name of its outermost state", and "The fighting cluster's outermost state cleans up in its OnExit".

- Restarting states
  - sibling transition to self
  
- Selector states
  - good for choosing first state (stand vs falling)
  - good for when sibling states can make sibling transitions to every other state with the same conditions - you "ping-pong" to the selector state

- Share functions via base states
  - Starting with StateWithOwner<T>, but also for any set of states
  
- Deferred transitions
  - storing Transitions to later return them in GetTransition
  
- Reusable states
	- Made possible with StateArgs + Deferred transitions

- Parallel HSMs
  - single HSM solves problem of being in many interdependent states
  - but what about being in many independent, but related, states at the same time?

- Sharing HSMs
  - Shared states (templated state for different Owner)
  - Shared HSM with state overrides

- RTTI --> this should probably be covered in the "setup" or "configuration" section

- Summary


### Chapter 5 - Best Practices ###

- Introduction

- Prefer InnerEntry + Sibling over Inner
  - One way to think about inner entry transitions is to see them as a mechanism to start a new *flat* state machine at the next depth level on the state stack. Each level of the stack can be seen as a flat state machine that siblings between different states; and any state can start a new flat state machine at the next level underneath it.
  OR
  - The key to authoring hierarchical state machines is to think about them as flat state machines (i.e. that only allows for sibling transitions) where any state can itself contain another flat state machine. When you use InnerEntryTransition from a state, you are effectively starting up an inner flat state machine.

- Scope data as deeply as possible (state, outer state, then owner)

- Clean up/restore in cluster's outermost state's OnExit

- Prefer inner states over inheriting states
  - talk about the two orthogonal axes: state stack vs inheritance chain. Confusing to mix both. Can be simpler to use the state stack: don't worry about forgetting to chaining virtual overrides, for example.
  
- Do as much as possible within a single ProcessStateTransitions (within a single frame, rather than over multiple frames)
	- Use transient 'Done' states instead of setting bools
	
- Use RAII classes as state data members

- Prefer having states drive actions (via StateValue for e.g.) over using IsInState outside the state machine.
	- Less coupled, easier to rename states, or add new states that exhibit the same behaviour, etc.

- Summary
