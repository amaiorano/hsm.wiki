## Introduction ##

In the last chapter, we covered the basics of how to author a hierarchical state machine using HSM. In this chapter, we will take a look at some advanced techniques that will aid in making your state machines easier to manage, and more expressive.


## StateValue ##

When working with hierarchical state machines, one common pattern that arises is setting a shared value in OnEnter, and restoring that same value in OnExit. In this section, we'll learn how to make use of a feature of HSM called StateValue to facilitate this common pattern.


### Without StateValue ###

Before we look at how to use the StateValue feature, we'll start with an example that sets/unsets values in states directly. Once again, this code demonstrates a possible state machine for a character controller:

```cpp
// state_value_without.cpp

#include "hsm/statemachine.h"

using namespace hsm;

class PhysicsComponent
{
public:
	void SetSpeed(float speed) {} // Stub
	void Move() {} // Stub
};

class Character
{
public:
	Character();
	void Update();

	// Public to simplify sample
	bool m_inWater;
	bool m_move;
	bool m_crawl;

private:
	friend struct CharacterStates;
	StateMachine mStateMachine;

	PhysicsComponent mPhysicsComponent;
	float mSpeedScale; // [0,1]
};

struct CharacterStates
{
	struct BaseState : StateWithOwner<Character>
	{
	};

	struct Alive : BaseState
	{
		virtual Transition GetTransition()
		{
			return InnerEntryTransition<OnGround>();
		}
	};

	struct OnGround : BaseState
	{
		virtual Transition GetTransition()
		{
			if (Owner().m_inWater)
				return SiblingTransition<Swim>();

			return InnerEntryTransition<Stand>();
		}
	};

	struct Stand : BaseState
	{
		virtual Transition GetTransition()
		{
			if (Owner().m_move)
				return SiblingTransition<Move>();

			return NoTransition();
		}
	};

	struct Move : BaseState
	{
		virtual Transition GetTransition()
		{
			if (!Owner().m_move)
				return SiblingTransition<Stand>();

			return InnerEntryTransition<Move_Walk>();
		}
	};

	struct Move_Walk : BaseState
	{
		float mLastSpeedScale;

		virtual void OnEnter()
		{
			mLastSpeedScale = Owner().mSpeedScale;
			Owner().mSpeedScale = 1.0f; // Full speed when moving normally
		}

		virtual void OnExit()
		{
			Owner().mSpeedScale = mLastSpeedScale;
		}

		virtual Transition GetTransition()
		{
			if (Owner().m_crawl)
				return SiblingTransition<Move_Crawl>();
			
			return NoTransition();
		}
	};

	struct Move_Crawl : BaseState
	{
		float mLastSpeedScale;

		virtual void OnEnter()
		{
			mLastSpeedScale = Owner().mSpeedScale;
			Owner().mSpeedScale = 0.5f; // Half speed when crawling
		}

		virtual void OnExit()
		{
			Owner().mSpeedScale = mLastSpeedScale;
		}

		virtual Transition GetTransition()
		{
			if (!Owner().m_crawl)
				return SiblingTransition<Move_Walk>();

			return NoTransition();
		}
	};

	struct Swim : BaseState
	{
		float mLastSpeedScale;

		virtual void OnEnter()
		{
			mLastSpeedScale = Owner().mSpeedScale;
			Owner().mSpeedScale = 0.3f; // ~1/3 speed when swimming
		}

		virtual void OnExit()
		{
			Owner().mSpeedScale = mLastSpeedScale;
		}

		virtual Transition GetTransition()
		{
			if (!Owner().m_inWater)
				return SiblingTransition<OnGround>();

			return NoTransition();
		}
	};
};

Character::Character()
	: m_inWater(false)
	, m_move(false)
	, m_crawl(false)
	, mSpeedScale(0.0f) // By default we don't move
{
	mStateMachine.Initialize<CharacterStates::Alive>(this);
	mStateMachine.SetDebugInfo("TestHsm", TraceLevel::Basic);
}

void Character::Update()
{
	// Update state machine
	mStateMachine.ProcessStateTransitions();
	mStateMachine.UpdateStates();

	// Move character
	const float MAX_SPEED = 100.0f;
	float currSpeed = mSpeedScale * MAX_SPEED;
	mPhysicsComponent.SetSpeed(currSpeed);
	mPhysicsComponent.Move();

	printf("Current speed: %f\n", currSpeed);
}

int main()
{
	Character character;
	character.Update();

	character.m_move = true;
	character.Update();

	character.m_crawl = true;
	character.Update();

	character.m_inWater = true;
	character.Update();

	character.m_inWater = false;
	character.m_move = false;
	character.m_crawl = false;
	character.Update();
}
```

Before we talk about the code, let's take a look at the plotHsm output for this state machine:

![state_value_without](images/ch4/state_value_without.cpp.dot.png)

Just from this plot, we can infer a few things about this character controller. We see the character can be either on the ground or swimming. While on ground, the character can stand or move, and while moving can be either walking or crawling.

In the example code, there is a class named PhysicsComponent that would be responsible for moving a physical representation of the character, handling collisions, etc. This class is stubbed out for simplicity. In Character::Update, we can see how the speed is computed and set on this PhysicsComponent before calling Move() on it:

```cpp
void Character::Update()
{
	// Update state machine
	mStateMachine.ProcessStateTransitions();
	mStateMachine.UpdateStates();

	// Move character
	const float MAX_SPEED = 100.0f;
	float currSpeed = mSpeedScale * MAX_SPEED;
	mPhysicsComponent.SetSpeed(currSpeed);
	mPhysicsComponent.Move();

	printf("Current speed: %f\n", currSpeed);
}
```

The idea is that the character can move at a max speed of 100 units per second, and the data member mSpeedScale is used to scale the max speed based on the character's current state. By default, mSpeedScale is initialized to 0 in the constructor, so by default, the character does not move. In the three states where the character can move, we find similar code to save/set/restore mSpeedScale:

```cpp
	struct Move_Walk : BaseState
	{
		float mLastSpeedScale;

		virtual void OnEnter()
		{
			mLastSpeedScale = Owner().mSpeedScale;
			Owner().mSpeedScale = 1.0f; // Full speed when moving normally
		}

		virtual void OnExit()
		{
			Owner().mSpeedScale = mLastSpeedScale;
		}
		<snip>
	};
		
	struct Move_Crawl : BaseState
	{
		float mLastSpeedScale;

		virtual void OnEnter()
		{
			mLastSpeedScale = Owner().mSpeedScale;
			Owner().mSpeedScale = 0.5f; // Half speed when crawling
		}

		virtual void OnExit()
		{
			Owner().mSpeedScale = mLastSpeedScale;
		}
		<snip>
	};
	
	struct Swim : BaseState
	{
		float mLastSpeedScale;

		virtual void OnEnter()
		{
			mLastSpeedScale = Owner().mSpeedScale;
			Owner().mSpeedScale = 0.3f; // ~1/3 speed when swimming
		}

		virtual void OnExit()
		{
			Owner().mSpeedScale = mLastSpeedScale;
		}
		
		<snip>
	};
```

In all three states, Move_Walk, Move_Crawl, and Swim, the following steps occur:
1) In OnEnter: save value of Owner().mSpeedScale into state data member mLastSpeedScale.
2) In OnEnter: set the value of Owner().mSpeedScale to a value that makes sense for that specific state.
3) In OnExit: as we exit the state, restore the value of Owner().mSpeedScale to what it was before the state was entered.

Now let's look at the output from this program:

```
HSM_1_TestHsm: Init    : struct CharacterStates::Alive
HSM_1_TestHsm:  Entry   : struct CharacterStates::OnGround
HSM_1_TestHsm:   Entry   : struct CharacterStates::Stand
Current speed: 0.000000
HSM_1_TestHsm:   Sibling : struct CharacterStates::Move
HSM_1_TestHsm:    Entry   : struct CharacterStates::Move_Walk
Current speed: 100.000000
HSM_1_TestHsm:    Sibling : struct CharacterStates::Move_Crawl
Current speed: 50.000000
HSM_1_TestHsm:  Sibling : struct CharacterStates::Swim
Current speed: 30.000002
HSM_1_TestHsm:  Sibling : struct CharacterStates::OnGround
HSM_1_TestHsm:   Entry   : struct CharacterStates::Stand
Current speed: 0.000000
```

From the output, we can see that the final speed is scaled appropriately depending on what state is on the state stack.


### With StateValue ###

This method of saving/setting/restoring a shared variable in a state works; however, it is such a common paradigm that HSM offers a feature named StateValue to make easier. Let's take a look at the same example, but this time using StateValue:

```cpp
// state_value_with.cpp

#include "hsm/statemachine.h"

using namespace hsm;

class PhysicsComponent
{
public:
	void SetSpeed(float speed) {} // Stub
	void Move() {} // Stub
};

class Character
{
public:
	Character();
	void Update();

	// Public to simplify sample
	bool m_inWater;
	bool m_move;
	bool m_crawl;

private:
	friend struct CharacterStates;
	StateMachine mStateMachine;

	PhysicsComponent mPhysicsComponent;
	hsm::StateValue<float> mSpeedScale; // [0,1]
};

struct CharacterStates
{
	struct BaseState : StateWithOwner<Character>
	{
	};

	struct Alive : BaseState
	{
		virtual Transition GetTransition()
		{
			return InnerEntryTransition<OnGround>();
		}
	};

	struct OnGround : BaseState
	{
		virtual Transition GetTransition()
		{
			if (Owner().m_inWater)
				return SiblingTransition<Swim>();

			return InnerEntryTransition<Stand>();
		}
	};

	struct Stand : BaseState
	{
		virtual Transition GetTransition()
		{
			if (Owner().m_move)
				return SiblingTransition<Move>();

			return NoTransition();
		}
	};

	struct Move : BaseState
	{
		virtual Transition GetTransition()
		{
			if (!Owner().m_move)
				return SiblingTransition<Stand>();

			return InnerEntryTransition<Move_Walk>();
		}
	};

	struct Move_Walk : BaseState
	{
		virtual void OnEnter()
		{
			SetStateValue(Owner().mSpeedScale) = 1.0f; // Full speed when moving normally
		}

		virtual Transition GetTransition()
		{
			if (Owner().m_crawl)
				return SiblingTransition<Move_Crawl>();
			
			return NoTransition();
		}
	};

	struct Move_Crawl : BaseState
	{
		virtual void OnEnter()
		{
			SetStateValue(Owner().mSpeedScale) = 0.5f; // Half speed when crawling
		}

		virtual Transition GetTransition()
		{
			if (!Owner().m_crawl)
				return SiblingTransition<Move_Walk>();

			return NoTransition();
		}
	};

	struct Swim : BaseState
	{
		virtual void OnEnter()
		{
			SetStateValue(Owner().mSpeedScale) = 0.3f; // ~1/3 speed when swimming
		}

		virtual Transition GetTransition()
		{
			if (!Owner().m_inWater)
				return SiblingTransition<OnGround>();

			return NoTransition();
		}
	};
};

Character::Character()
	: m_inWater(false)
	, m_move(false)
	, m_crawl(false)
	, mSpeedScale(0.0f) // By default we don't move
{
	mStateMachine.Initialize<CharacterStates::Alive>(this);
	mStateMachine.SetDebugInfo("TestHsm", TraceLevel::Basic);
}

void Character::Update()
{
	// Update state machine
	mStateMachine.ProcessStateTransitions();
	mStateMachine.UpdateStates();

	// Move character
	const float MAX_SPEED = 100.0f;
	float currSpeed = mSpeedScale * MAX_SPEED;
	mPhysicsComponent.SetSpeed(currSpeed);
	mPhysicsComponent.Move();

	printf("Current speed: %f\n", currSpeed);
}

int main()
{
	Character character;
	character.Update();

	character.m_move = true;
	character.Update();

	character.m_crawl = true;
	character.Update();

	character.m_inWater = true;
	character.Update();

	character.m_inWater = false;
	character.m_move = false;
	character.m_crawl = false;
	character.Update();
}
```

The first difference to notice is that the former declaration 'float mSpeedScale;' has now become:

```cpp
	hsm::StateValue<float> mSpeedScale; // [0,1]
```

Consequently, the three states that set mSpeedScale have also changed and have become much simpler:

```cpp
	struct Move_Walk : BaseState
	{
		virtual void OnEnter()
		{
			SetStateValue(Owner().mSpeedScale) = 1.0f; // Full speed when moving normally
		}
		<snip>
	};

	struct Move_Crawl : BaseState
	{
		virtual void OnEnter()
		{
			SetStateValue(Owner().mSpeedScale) = 0.5f; // Half speed when crawling
		}
		<snip>
	};

	struct Swim : BaseState
	{
		virtual void OnEnter()
		{
			SetStateValue(Owner().mSpeedScale) = 0.3f; // ~1/3 speed when swimming
		}
		<snip>
	};
```

Notice how we no longer have a local data member in each state to save the original value, nor an OnExit to restore it. All we need to do is call SetStateValue(myStateValue) = newValue, and we're done.

The output from the program is the same as before:

```
HSM_1_TestHsm: Init    : struct CharacterStates::Alive
HSM_1_TestHsm:  Entry   : struct CharacterStates::OnGround
HSM_1_TestHsm:   Entry   : struct CharacterStates::Stand
Current speed: 0.000000
HSM_1_TestHsm:   Sibling : struct CharacterStates::Move
HSM_1_TestHsm:    Entry   : struct CharacterStates::Move_Walk
Current speed: 100.000000
HSM_1_TestHsm:    Sibling : struct CharacterStates::Move_Crawl
Current speed: 50.000000
HSM_1_TestHsm:  Sibling : struct CharacterStates::Swim
Current speed: 30.000002
HSM_1_TestHsm:  Sibling : struct CharacterStates::OnGround
HSM_1_TestHsm:   Entry   : struct CharacterStates::Stand
Current speed: 0.000000
```

### How does it work? ###

The StateValue\<T> template class is a light wrapper around any type T (float in our example) that provides *read-only* access to the value that's wrapped. The only way to modify the wrapped value is by invoking State::SetStateValue *from within a state*, which returns a modifiable reference to the wrapped value.

When you call SetStateValue in a state member function, the state saves a pointer to the wrapped variable as well as its original value when SetStateValue was called. When the state is destroyed, and after OnExit is called, the wrapped variable's value is restored to the value that was saved on the state.


### Initializing StateValues ###

One important thing to note about StateValue is that you should initialize it with a default value via the StateValue constructor. In our example, as ```hsm::StateValue<float> mSpeedScale``` is a data member of the owner Character class, we initialize it in the constructor's initialization list:

```cpp
Character::Character()
	: m_inWater(false)
	, m_move(false)
	, m_crawl(false)
	, mSpeedScale(0.0f) // By default we don't move
```

Sometimes you will want to initialize a StateValue after the constructor is called; for instance, in a Reset function on the owner class. For this, you can use StateValue::SetInitialValue. Of course, this function essentially allows you to bypass the read-only access to the wrapped value, but you should *never* use it once the state machine has been updated, as this could invalidate values set by states.


### Reading StateValues ###

Another thing to note about StateValue is that it provides an implicit cast to const T&, which means you can treat the variable as its wrapped type when reading it, as is done in the example:

```cpp
	const float MAX_SPEED = 100.0f;
	float currSpeed = mSpeedScale * MAX_SPEED;
```

Here, the compiler implicitly casts mSpeedScale to const float& to multiply it with MAX_SPEED.

In certain cases, the compiler will not be able to implicitly cast to const T&, in which case you can either explicitly cast yourself (e.g. ```static_cast<float>(mSpeedScale)```), or you can simply invoke the StateValue::Value function instead (e.g. ```mSpeedScale.Value()```).


### Modifying StateValues ###

It may seem odd that State::SetStateValue returns a modifiable reference to the variable it wraps. Why not pass in the new value as a second parameter? The reason is that a StateValue can be used to wrap not only fundamental types like bool, float, and int, but also aggregate types like structs or classes. In the case of aggregate types, it is useful to be able to retrieve a reference to the type in order to modify a single field, or invoke a single function.

For example, we could define a StateValue that wraps a struct as follows:

```cpp
struct MoveParams
{
	MoveParams() : mSpeed(0.0f), mGravity(-9.8f) {}
	float mSpeed;
	float mGravity;
};

StateValue<MoveParams> mMoveParams;
```

In our states, we'd be able to modify any field of our struct easily:

```cpp
SetStateValue(Owner().mMoveParams).mGravity = 0.0f; // In this state, we're in space!
```

When the state exits, the fields that were modified on the struct would be restored. There is no specical handling here - the entire struct is saved on the state when SetStateValue is first called, and restored entirely when the state exits.


### When to modify StateValues ###

In the example above, we modify the StateValue mSpeedScale in the OnEnter function of our three states; however, nothing stops you from modifying StateValues from other functions in a state. For instance, it can be useful to change a value dynamically in a state's Update function. When a state modifies a StateValue, it will save the original value only *the first time* it modifies it. Subsequent writes to the StateValue will simply modify its value, and when the state exits, it will restore the original value, as expected.

For example, in the Swim state's OnEnter, we set mSpeedScale to 0.3; however, we could instead set mSpeedScale to a range of values from 0 to 0.3 based on how long the user presses movement input in Swim's Update function. When transitioning away from the Swim state, mSpeedScale would return to whatever value it had before Swim was entered.
