## Introduction ##

In the first chapter, we learned how to use HSM to author *flat* state machines. Although HSM is perfectly suited to creating flat state machines, it's *killer feature* is its built-in support for hierarchical state machines. In this chapter, we'll learn how to author hierarchical state machines with HSM.

## Why Use Hierarchical State Machines? ##

The best way to understand why a hierarchical state machine is useful is with an example. Our example will be that of a typical state machine we'd build for a character controller in a video game. We first start out with a simple, flat state machine, much like the ones we saw in Chapter 1:

![fsm-1](images/fsm-1.jpg)

We have 3 states with certain transitions between them. Both Stand and Move can transition between each other, based on speed, and if the character's health drops to 0, in either state we make sure to go to Dead. Now let's add a few more states and transitions:

![fsm-2](images/fsm-2.jpg)

We've added 3 new states: Jump, Crouch, and Shoot. Although it looks like a big mess of arrows, if you look carefully, you will see that the transitions make sense: you can Jump, Crouch, or Shoot from both Stand and Move, and from all states, you must be able to go to Dead.

Now the fact that this looks like a big mess on a picture is not just because it's on a picture - this type of mess translates into code as well. If you've ever had to write a flat state machine in code that had more than just a few states, and many possible transitions, you've quickly learned how difficult it can be to manage. Indeed, it is very common for bugs to creep up at the 11th hour because you forgot a transition to a state from one that you never thought would require it.

The truth is, the complexity of a flat state machine is often exponentially proportional to the number of states it contains. When you add a new state, the number of transitions that need to be added increase as the state machine itself grows. For example, if we were to add a Hurt state to the above state machine, we'd need to add a transition to Hurt from all states except Dead.

The problem with flat state machines is that all states are treated as independent units: you can only be in one state at time. However, often it would make sense to be in more than one state at the same time. For example, let's say we introduce the state Alive to represent the opposite of Dead. Alive would transition to dead as long as health <= 0. Now logically, it makes sense to say that as long as you're in any of the states except for Dead in our example above, you should also be in Alive. Indeed, when you're standing, moving, crouching, and shooting, you're still alive, right?

Here's an example of what such a state machine could look like:

![hsm-1](images/hsm-1.jpg)

As you can see, most states have been grouped into the new Alive state, which is now the only one that transitions to the Dead state. This is exactly what a hierarchical state machine is: it provides a way of nesting states within other states.

Here's another version of this HSM with some more state nesting:

![hsm-2](images/hsm-2.jpg)

In this version, we've grouped Stand, Move, and Crouch into a Locomotion state, which is itself an inner state of Alive. Not only has the number of transitions greatly reduced, it's much easier to understand the state machine. For instance, we can see that whether you're standing, crouching, or moving, you can start shooting, but you can't shoot while jumping. Thus, by making our flat state machine a hierarchical one, we can more easily infer the rules of our character controller.

Hopefully by now you can see how useful hierarchical state machines can be. The rest of this chapter will delve into how to use HSM to implement these types of state machines.

## Drawing HSMs ##

The images in the previous section displayed state nesting as concentric circles. Although this is useful for understanding the concept of hierarchical state machines, it's not practical to draw them this way for larger state machines with many levels of nesting. The rest of this book uses the output from plotHsm, which takes a different approach to representing state hierarchies. For instance, this state machine:

![hsm-2](images/hsm-2.jpg)

... looks like this using plotHsm:

![drawing_hsms](images/drawing_hsms.cpp.dot.png)

Here are some tips for understanding this output:
- The number in parentheses is the depth level of the state
- State colors are brighter for more deeply nested states
- Solid lines represent *inner transitions* (from an outer state to an inner state)
- Dotted lines represent *sibling transitions*

Finally, plotHsm will group states together into *clusters* based on the state name: if a set of states share the same prefix followed by an underscore in their name, they will be grouped together. For instance:

![drawing_hsms_clusters](images/drawing_hsms_clusters.cpp.dot.png)

Because we've prefixed the state names for Crouch, Move, and Stand with "Locomotion_", plotHsm clusters the states into a box labelled "Locomotion". This can be especially useful in understanding larger state machines where you'll typically have many state clusters at the same depth level. Of course, it can be cumbersome to prefix all your state names this way, so we recommend doing it to group the deepest, or innermost, set of states.


## Inner and Outer States ##

When talking (or writing) about hierarchical state machines, people often use the terms *parent* and *child* when describing the relationship between a state and its nested state. In HSM, we opt instead to use the terms *outer* and *inner* instead. We do this to avoid confusion with the fact that states are actually C++ polymorphic classes, so a parent/child relationship already exists at the class hierarchy level (e.g. any state is a *child* class of hsm::State).

There are a few other terms we use to describe the relationships between states along with outer and inner: *sibling*, *immediate*, and *root*. The best way to define these is with an example:

![drawing_hsms](images/drawing_hsms.cpp.dot.png)

We can describe the state relationships in the state machine above as follows:
- Shoot, Locomotion, Jump, Crouch, Move, and Stand are inner states of Alive
- Shoot, Locomotion, and Jump are *inner* states of Alive
- Shoot, Locomotion, and Jump are also *immediate inner* states of Alive
- Crouch, Move, and Stand are *immediate inner* states of Locomotion
- Alive is the *outer* state of Shoot, Locomotion, Jump, Crouch, Move, and Stand
- Alive is the *immediate outer* state of Shoot, Locomotion, and Jump
- Dead is **not** an outer state
- Alive and Dead are *root* states of the state machine
- Alive and Dead are *sibling* states
- Shoot, Locomotion, Jump are *sibling* states
- Crouch, Move, and Stand are *sibling* states
- If you're in the Move state, you're also in the Locomotion state and the Alive state
- If you're in the Shoot state, you're also in the Alive state

This is the terminology that is used throughout this book as well as in the HSM code.

