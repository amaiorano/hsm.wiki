## Outline ##

## Sections ##

- high level: states and hierarchical state machines
	- why a state machine library?
	- 

- What is a state?
	- represents state ("is a")
	- may holds data only valid for current state
	- determines what transitions can be made *from* this state

- A stack of states
	- the StateMachine class manages a stack of states
	- this is what makes it hierarchical
	- explicit: you can query the state stack
	- implicit: state stack is modified only via transitions


- States as classes
	- 4 overridable functions: OnEnter, OnExit, GetTransition, Update

- StateMachine
	- state stack management
	- processing transitions

- Transitions
	- transition type + target state
	- 3 types: Sibling, Inner, InnerEntry
	- is a type: deferred transitions

- Data ownership: state, outer state, owner

- RTTI
- StateArgs
- StateValue


### Quick Tutorial ###
-  


## To Do ##

- Instead of using std::string and std::stack directly, write wrappers around these types and have HSM use these wrappers. This will make it easier for clients to wrap their own types, using these wrappers as templates. 

- Bring C# version up to par and push to Github
