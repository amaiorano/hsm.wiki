## Introduction ##

By now you should be fairly comfortable with how HSM works, and have been exposed to many different techniques on how to use it. This chapter will focus on some best practices to follow when developing state machines with HSM. Many of these were already covered to some degree in the previous chapters, so the aim of this chapter is to provide a high level summary of what you should or should not do.

Before we begin, it's important to understand that these best practices are derived from years of experience implementing state machines in real software. Having said that, they are not hard and fast rules, and in certain cases, it may make sense to go against them. As usual, you'll have to use your judgement.


## Prefer InnerEntry + Sibling to Inner ##

Inner transitions are almost never the right type of transition to use. The only times it makes sense to use Inner transitions is when a state needs to force transitions to specific inner states immediately. Typically, these inner states map directly to an enum value or to a series of simple if-else conditions, for example:

```cpp
	struct Locomotion : BaseState
	{
		virtual Transition GetTransition()
		{
			if (Owner().PressedMove())
				return InnerTransition<Move>();
			else
				return InnerTransition<Stand>();
		}
	};
```

The key thing to realize about Inner transitions is that inner states have no control over _when_ and _where_ transitions between siblings occur. The outer state is the "boss". This becomes problematic as soon as you want an inner state to have some control over its transitions; for instance, in the example above, let's say that when we stop pressing the move input, we want the character to play a stopping animation before going to Stand. Using Inner transitions would make this very awkward:

```cpp
	struct Locomotion : BaseState
	{
		bool mStopping;
	
		Locomotion() : mStopping(false) {}
	
		virtual Transition GetTransition()
		{
			if (Owner().PressedMove())
			{
				return InnerTransition<Move>();
			}
			else if (IsInInnerState<Move>()) // We were in Move and just stopped pressing move input
			{
				mStopping = true;
			}
			
			if (mStopping && IsInInnerState<Stop_Done>()) // Stop animation complete?
			{
				mStopping = false;
			}
			
			if (mStopping)
			{
				return InnerTransition<Stop>();
			}
			
			return InnerTransition<Stand>();
		}
	};
	
	struct Stand : BaseState
	{
		virtual void OnEnter()
		{
			PlayAnim("Stand");
		}
	};

	struct Move : BaseState
	{
		virtual void OnEnter()
		{
			PlayAnim("Move");
		}
	};
	
	struct Stop : BaseState	
	{
		virtual void OnEnter()
		{
			PlayAnim("Stop");
		}
		
		virtual Transition GetTransition()
		{
			if (IsAnimDone())
				return SiblingTransition<Stop_Done>();
			
			return NoTransition();
		}
	};
	
	struct Stop_Done : BaseState
	{
	};	
```

The transition logic above is not easy to follow. The main problem is that the outer state, Locomotion, is deeply coupled with the transition logic of its inner states. Let's rewrite the above logic using InnerEntry + Sibling transitions:

```cpp
	struct Locomotion : BaseState
	{
		virtual Transition GetTransition()
		{
			return InnerEntryTransition<Stand>();
		}
	};
	
	struct Stand : BaseState
	{
		virtual void OnEnter()
		{
			PlayAnim("Stand");
		}
	
		virtual Transition GetTransition()
		{
			if (Owner().PressedMove())
				return SiblingTransition<Move>();
				
			return NoTransition();
		}
	};

	struct Move : BaseState
	{
		virtual void OnEnter()
		{
			PlayAnim("Move");
		}
	
		virtual Transition GetTransition()
		{
			if (Owner().PressedMove())
				return SiblingTransition<Stop>();
				
			return NoTransition();
		}
	};
	
	struct Stop : BaseState	
	{
		virtual void OnEnter()
		{
			PlayAnim("Stop");
		}
	
		virtual Transition GetTransition()
		{
			if (Owner().PressedMove())
				return SiblingTransition<Move>();
				
			if (IsAnimDone())
				return SiblingTransition<Stand>();
				
			return NoTransition();
		}
	};
```

Understanding the transition logic in this second version is much easier. The three states, Stand, Move, and Stop, form a flat state machine that take care of transitioning between each other. The outer state, Locomotion, simply chooses the initial state, Stand in this case, and doesn't interfere afterwards.

In general, InnerEntry transitions coupled with Sibling transitions is almost always the best way to manage a state machine. The main reason is that it allows inner states full control over its sibling transitions. In effect, when an outer state uses an InnerEntry transition, it is starting up a new flat state machine. It is easier to both reason about and manipulate flat state machines. Using InnerEntry + Sibling transitions allows you to build your hierarchical state machine as a series of flat state machines, where certain states push new flat state machines.


## Nest state-related variables as deeply as possible ##

When working with HSM, you often find yourself wondering where to declare state-related variables. In general, try to nest your variables as deeply as possible; that is, prefer the following order from most deeply nested to least:

1. State : if your variable is only used by a single state, make it a data member of the state. This way, the lifetime of the variable is tied to that of the state instance.

2. Outer State : if your variable must be accessed by a set of states, make it a data member of a common outer state. This is described in detail in the section [Storing Data on Cluster Root State](Chapter-4.-Advanced-Techniques#storing-data-on-cluster-root-state).

3. Owner : if your variable must be accessed by many states in your state machine, make it a data member of the owner class.

Note that if you find yourself needing to often reset a state-related variable declared on the owner class because it would otherwise contain "stale" data, you are likely in a situation where this variable should be more deeply nested - perhaps on a state cluster. If this is not the case, [consider using a state value](Chapter-4.-Advanced-Techniques#statevalue) instead to have its value automatically reset to a default value on state exit.
