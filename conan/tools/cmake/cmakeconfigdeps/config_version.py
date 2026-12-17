import textwrap

import jinja2

from conan.internal.util.templates import compiled_template


class ConfigVersionTemplate2:
    """
    foo-config-version.cmake / FooConfigVersion.cmake

    Thin Jinja renderer. Filename and context are built by CMakeConfigDeps.
    """
    def __init__(self, filename, context):
        self._filename = filename
        self._context = context

    @property
    def filename(self):
        return self._filename

    def content(self):
        t = compiled_template(self._template, undefined=jinja2.StrictUndefined)
        return t.render(self._context)

    # https://gitlab.kitware.com/cmake/cmake/blob/master/Modules/BasicConfigVersion-SameMajorVersion.cmake.in
    # This will be at XXX-config-version.cmake
    # AnyNewerVersion|SameMajorVersion|SameMinorVersion|ExactVersion
    _template = textwrap.dedent("""\
            set(PACKAGE_VERSION "{{ version }}")

            {% if policy == "ExactVersion" %}
            if("{{ version }}" MATCHES "^([0-9]+)\\\\.([0-9]+)\\\\.([0-9]+)")
                set(CVF_VERSION_NO_TWEAK "${CMAKE_MATCH_1}.${CMAKE_MATCH_2}.${CMAKE_MATCH_3}")
            else()
                set(CVF_VERSION_NO_TWEAK "{{ version }}")
            endif()
            if(PACKAGE_FIND_VERSION MATCHES "^([0-9]+)\\\\.([0-9]+)\\\\.([0-9]+)")
                set(REQUESTED_VERSION_NO_TWEAK "${CMAKE_MATCH_1}.${CMAKE_MATCH_2}.${CMAKE_MATCH_3}")
            else()
                set(REQUESTED_VERSION_NO_TWEAK "${PACKAGE_FIND_VERSION}")
            endif()
            if(REQUESTED_VERSION_NO_TWEAK STREQUAL CVF_VERSION_NO_TWEAK)
                set(PACKAGE_VERSION_COMPATIBLE TRUE)
            else()
                set(PACKAGE_VERSION_COMPATIBLE FALSE)
            endif()
            if(PACKAGE_FIND_VERSION STREQUAL PACKAGE_VERSION)
                set(PACKAGE_VERSION_EXACT TRUE)
            endif()
            {% else %}
            if(PACKAGE_VERSION VERSION_LESS PACKAGE_FIND_VERSION)
                set(PACKAGE_VERSION_COMPATIBLE FALSE)
            else()
                {% if policy == "AnyNewerVersion" %}
                set(PACKAGE_VERSION_COMPATIBLE TRUE)
                {% elif policy == "SameMajorVersion" %}
                if("{{ version }}" MATCHES "^([0-9]+)\\\\.")
                    set(CVF_VERSION_MAJOR {{ '${CMAKE_MATCH_1}' }})
                else()
                    set(CVF_VERSION_MAJOR "{{ version }}")
                endif()

                if(PACKAGE_FIND_VERSION_MAJOR STREQUAL CVF_VERSION_MAJOR)
                    set(PACKAGE_VERSION_COMPATIBLE TRUE)
                else()
                    set(PACKAGE_VERSION_COMPATIBLE FALSE)
                endif()
                {% elif policy == "SameMinorVersion" %}
                if("{{ version }}" MATCHES "^([0-9]+)\\\\.([0-9]+)")
                    set(CVF_VERSION_MAJOR "${CMAKE_MATCH_1}")
                    set(CVF_VERSION_MINOR "${CMAKE_MATCH_2}")
                else()
                    set(CVF_VERSION_MAJOR "{{ version }}")
                    set(CVF_VERSION_MINOR "")
                endif()
                if((PACKAGE_FIND_VERSION_MAJOR STREQUAL CVF_VERSION_MAJOR) AND
                    (PACKAGE_FIND_VERSION_MINOR STREQUAL CVF_VERSION_MINOR))
                  set(PACKAGE_VERSION_COMPATIBLE TRUE)
                else()
                  set(PACKAGE_VERSION_COMPATIBLE FALSE)
                endif()
                {% endif %}

                if(PACKAGE_FIND_VERSION STREQUAL PACKAGE_VERSION)
                    set(PACKAGE_VERSION_EXACT TRUE)
                endif()
            endif()
            {% endif %}
            """)
