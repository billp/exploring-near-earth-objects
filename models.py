"""Represent models for near-Earth objects and their close approaches.

The `NearEarthObject` class represents a near-Earth object. Each has a unique
primary designation, an optional unique name, an optional diameter, and a flag
for whether the object is potentially hazardous.

The `CloseApproach` class represents a close approach to Earth by an NEO. Each
has an approach datetime, a nominal approach distance, and a relative approach
velocity.

A `NearEarthObject` maintains a collection of its close approaches, and a
`CloseApproach` maintains a reference to its NEO.

The functions that construct these objects use information extracted from the
data files from NASA, so these objects should be able to handle all of the
quirks of the data set, such as missing names and unknown diameters.

You'll edit this file in Task 1.
"""
from helpers import cd_to_datetime, datetime_to_str


class NearEarthObject:
    """A near-Earth object (NEO).

    An NEO encapsulates semantic and physical parameters about the object, such
    as its primary designation (required, unique), IAU name (optional), diameter
    in kilometers (optional - sometimes unknown), and whether it's marked as
    potentially hazardous to Earth.

    A `NearEarthObject` also maintains a collection of its close approaches -
    initialized to an empty collection, but eventually populated in the
    `NEODatabase` constructor.
    """

    def __init__(self, designation='', name=None, diameter=float('nan'),
                 hazardous=False, **info):
        """Create a new `NearEarthObject`.

        :param designation: The primary designation of this NEO (required, unique).
        :param name: The IAU name of this NEO, or `None` if it has no name.
        :param diameter: The diameter, in kilometers, of this NEO, or NaN if unknown.
        :param hazardous: Whether NASA has marked this NEO as potentially hazardous.
        :param info: A dictionary of excess keyword arguments supplied to the constructor.
        """
        # Coerce the supplied (possibly raw) values to their proper types and
        # handle the edge cases present in NASA's data set.
        self.designation = str(designation)

        # A missing name (empty string or None) is represented by `None`.
        self.name = str(name) if name else None

        # A missing diameter is represented by `float('nan')`.
        try:
            self.diameter = float(diameter)
        except (TypeError, ValueError):
            self.diameter = float('nan')

        # `hazardous` may arrive as a bool or as a raw 'Y'/'N' string.
        if isinstance(hazardous, str):
            self.hazardous = hazardous.strip().upper() in ('Y', 'TRUE')
        else:
            self.hazardous = bool(hazardous)

        # Create an empty initial collection of linked approaches.
        self.approaches = []

    @property
    def fullname(self):
        """Return a representation of the full name of this NEO."""
        if self.name:
            return f"{self.designation} ({self.name})"
        return self.designation

    def __str__(self):
        """Return `str(self)`."""
        hazard = "is" if self.hazardous else "is not"
        return (f"NEO {self.fullname} has a diameter of {self.diameter:.3f} km "
                f"and {hazard} potentially hazardous.")

    def __repr__(self):
        """Return `repr(self)`, a computer-readable string representation of this object."""
        return f"NearEarthObject(designation={self.designation!r}, name={self.name!r}, " \
               f"diameter={self.diameter:.3f}, hazardous={self.hazardous!r})"

    def serialize(self):
        """Return a dictionary of this NEO's attributes for CSV/JSON serialization."""
        return {
            'designation': self.designation,
            'name': self.name if self.name else '',
            'diameter_km': self.diameter,
            'potentially_hazardous': self.hazardous,
        }


class CloseApproach:
    """A close approach to Earth by an NEO.

    A `CloseApproach` encapsulates information about the NEO's close approach to
    Earth, such as the date and time (in UTC) of closest approach, the nominal
    approach distance in astronomical units, and the relative approach velocity
    in kilometers per second.

    A `CloseApproach` also maintains a reference to its `NearEarthObject` -
    initially, this information (the NEO's primary designation) is saved in a
    private attribute, but the referenced NEO is eventually replaced in the
    `NEODatabase` constructor.
    """

    def __init__(self, designation='', time=None, distance=0.0, velocity=0.0,
                 neo=None, **info):
        """Create a new `CloseApproach`.

        :param designation: The primary designation of the NEO making this approach.
        :param time: The date and time, in UTC, of closest approach (NASA `cd` format).
        :param distance: The nominal approach distance, in astronomical units.
        :param velocity: The velocity, in km/s, of the NEO relative to Earth.
        :param neo: The `NearEarthObject` making this close approach, if known.
        :param info: A dictionary of excess keyword arguments supplied to the constructor.
        """
        self._designation = str(designation)
        # `time` arrives as a NASA-formatted calendar string; store a datetime.
        self.time = cd_to_datetime(time) if time else None
        self.distance = float(distance)
        self.velocity = float(velocity)

        # Create an attribute for the referenced NEO, originally None.
        self.neo = neo

    @property
    def time_str(self):
        """Return a formatted representation of this `CloseApproach`'s approach time.

        The value in `self.time` should be a Python `datetime` object. While a
        `datetime` object has a string representation, the default representation
        includes seconds - significant figures that don't exist in our input
        data set.

        The `datetime_to_str` method converts a `datetime` object to a
        formatted string that can be used in human-readable representations and
        in serialization to CSV and JSON files.
        """
        return datetime_to_str(self.time)

    @property
    def fullname(self):
        """Return the full name of the NEO making this close approach."""
        if self.neo is not None:
            return self.neo.fullname
        return self._designation

    def __str__(self):
        """Return `str(self)`."""
        return (f"On {self.time_str}, '{self.fullname}' approaches Earth at a "
                f"distance of {self.distance:.2f} au and a velocity of "
                f"{self.velocity:.2f} km/s.")

    def __repr__(self):
        """Return `repr(self)`, a computer-readable string representation of this object."""
        return f"CloseApproach(time={self.time_str!r}, distance={self.distance:.2f}, " \
               f"velocity={self.velocity:.2f}, neo={self.neo!r})"

    def serialize(self):
        """Return a dictionary of this close approach's attributes for serialization."""
        return {
            'datetime_utc': self.time_str,
            'distance_au': self.distance,
            'velocity_km_s': self.velocity,
        }
