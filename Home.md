## About ##

HSM, short for Hierarchical State Machine, is an open-source C++ framework library that can be used to simplify the organization of state-driven code. The implementation is partially inspired by the UML State Machine or UML Statechart as well as by the UnrealScript State system in Unreal Engine 3.


## Benefits ##

Most state-driven code can benefit from using any type of state machine library; however, HSM provides the following specific benefits:

- *Simple to use:* making use of HSM is fairly straightforward;
- *Easy to understand:* reading HSM code and understanding how it works is often much simpler than in similar systems mainly due to how transition logic is implemented inline rather than in a table;
- *Easy to debug:* similarly, since there are no transition table lookups, debugging the state machine is simple;
- *Scalable:* although its main purpose is to provide a method for nesting states, HSM can also be used for single-layer, or flat, state machines with very little overhead;
- *Performance:* HSM has been written with performance in mind.

HSM is particularly well suited to real-time systems, games, or any environment where state changes are made frequently based on complex conditions. However, this does not preclude its use in any other type of software.
