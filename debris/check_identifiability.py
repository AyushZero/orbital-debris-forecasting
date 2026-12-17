"""Synthetic drag-only recovery with and without one independently known A/m."""
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from .prepare import atomic


def experiment():
    rng = np.random.default_rng(42)
    area = np.array([.008,.014,.023,.037,.055])
    log_scale, storm_response = np.log(1.4), .22
    # Treat within-arc drag exposure as known. Base mass density times time and speed squared.
    exposure = np.array([.011,.018,.028,.049,.062,.083])
    activity = np.array([-1.,-.6,-.2,.1,.7,1.])
    noiseless_dv = area[:,None]*exposure*np.exp(log_scale+storm_response*activity)
    noise_sd = 2e-5
    measured = noiseless_dv+rng.normal(0,noise_sd,noiseless_dv.shape)
    result = dict(true_area=area.tolist(),true_density_scale=np.exp(log_scale),
                  true_storm_response=storm_response,noise_sd_m_s=noise_sd)
    for anchor in (False,True):
        runs = []
        for _ in range(5):
            initial = np.r_[rng.normal(0,.8),rng.normal(0,.3),
                            np.log(.02)+rng.normal(0,.6,len(area)-int(anchor))]
            def unpack(model):
                log_area = np.r_[np.log(area[0]),model[2:]] if anchor else model[2:]
                return np.exp(model[0]),model[1],np.exp(log_area)
            def residual(model):
                scale, response, est_area = unpack(model)
                prediction = est_area[:,None]*exposure*scale*np.exp(response*activity)
                return ((prediction-measured)/noise_sd).ravel()
            fit = least_squares(residual,initial,diff_step=1e-5, max_nfev=400)
            scale, response, est_area = unpack(fit.x)
            sv = np.linalg.svd(fit.jac,compute_uv=False)
            runs.append(dict(scale=scale,storm_response=response,area=est_area.tolist(),
                             cost=fit.cost,success=bool(fit.success),
                             jacobian_min_max_ratio=sv[-1]/sv[0]))
        result["known_first_area" if anchor else "unanchored"] = runs
    return result


if __name__ == "__main__":
    result = experiment()
    atomic(Path("results/identifiability-fixture.json"), result)
    for name in ("unanchored","known_first_area"):
        print(name,"density scales",[round(f["scale"],6) for f in result[name]])
