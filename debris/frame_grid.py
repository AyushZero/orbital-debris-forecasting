"""Reuse Astropy's TEME-to-GCRS rotations across nearby historical epochs."""
import numpy as np

from .prepare import transform


class FrameGrid:
    # TEME and GCRS are both quasi-inertial. Their relative rotation evolves
    # slowly. Grid knots are propagated by the same Astropy transformation.
    interval = 1800.

    def __init__(self):
        self.knots = {}

    def populate(self, indices):
        missing = np.array(sorted(set(indices)-self.knots.keys()),dtype=np.int64)
        if not len(missing):
            return
        epochs = missing*self.interval
        states = np.zeros((3*len(epochs),8))
        states[:,0] = np.repeat(epochs,3)
        states[:,1:4] = np.tile(1000*np.eye(3),(len(epochs),1))
        result = transform(states)
        positions = result[:,1:4].reshape(-1,3,3)/1e6
        derivatives = result[:,4:7].reshape(-1,3,3)/1e6
        self.knots.update(zip(missing,zip(positions,derivatives)))

    def __call__(self, rows):
        result = np.array(rows,dtype=float,copy=True)
        t = result[:,0]/self.interval
        lower = np.floor(t).astype(np.int64)
        unique, inverse = np.unique(lower,return_inverse=True)
        self.populate(np.r_[unique,unique+1])
        left, dleft = (np.stack(values) for values in zip(*(self.knots[i] for i in unique)))
        right, dright = (np.stack(values) for values in zip(*(self.knots[i+1] for i in unique)))
        pos = result[:,1:4]*1000
        vel = result[:,4:7]*1000

        def apply(v, matrices):
            return np.einsum("ni,nij->nj",v,matrices[inverse])

        f = (t-lower)[:,None]
        # Cubic Hermite below is written as left + f*(linear + f*(quadratic + f*cubic)).
        linear = self.interval*dleft
        right_tangent = self.interval*dright
        delta = right-left
        quadratic = 3*delta-2*linear-right_tangent
        cubic = -2*delta+linear+right_tangent
        result[:,1:4] = apply(pos,left)+f*(apply(pos,linear)+f*(apply(pos,quadratic)+f*apply(pos,cubic)))
        rotated_velocity = apply(vel,left)+f*(apply(vel,linear)+f*(apply(vel,quadratic)+f*apply(vel,cubic)))
        induced_velocity = (apply(pos,linear)+f*(2*apply(pos,quadratic)+3*f*apply(pos,cubic)))/self.interval
        result[:,4:7] = rotated_velocity+induced_velocity
        return result
