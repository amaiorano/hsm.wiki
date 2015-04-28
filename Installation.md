## Setup Build Environment ##

The library is made up of a few header files and a single cpp file: statemachine.cpp. To make use of it, you are expected to build the cpp file as part of your compilation step, and make the headers available for inclusion.

1. Clone or download a zip of the source code

2. Assuming the root directory is named "hsm", add "hsm/include" to your compiler's INCLUDE path. This is recommended so that including hsm headers with take the form: ```#include "hsm/statemachine.h"```

3. Add hsm/src/statemachine.cpp to your compilation step

4. Modify hsm/include/hsm/config.h to match your environment and project-specific settings (more on this below) 


## Configuration ##

By default, HSM is configured to be compatible with standard C++ projects, making use of certain STL types, default operator new and operator delete, etc. However, many projects do not make use of the standard types, or provide their own types optimized for their target platform. Thus, the library provides a single header file, hsm/config.h, with macros and typedefs used by the library. This file can be modified to configure HSM to better fit the code environment it's being used in.

Most of the contents of config.h are self-explanatory; here are a couple of notes for some of the configurable types and definitions:

* HSM_STD_VECTOR and HSM_STD_STRING are expected to define types that provide a subset of the std::vector and std::string functionality, respectively. Some code bases avoid using the STL, and define their own types, which are not necessarily compatible with the STL in terms of interface. In this case, one solution would be to provide a wrapper that implements the functionality subset of the STL types to your own types. If this proves too difficult, it may be simpler to replace HSM code that makes use of these types with your own. 
