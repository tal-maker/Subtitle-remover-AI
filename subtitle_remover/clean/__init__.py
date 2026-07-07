from .base import CleanRequest, CleaningProvider, ProviderError


def get_provider(name: str, **kwargs) -> CleaningProvider:
    if name == "seedance":
        from .seedance import SeedanceProvider
        return SeedanceProvider(**kwargs)
    if name == "seedance-fast":
        from .seedance import SeedanceProvider
        return SeedanceProvider(fast=True, **kwargs)
    if name == "wan-vace":
        from .wan_vace import WanVaceProvider
        return WanVaceProvider(**kwargs)
    if name == "local":
        from .local import LocalInpaintProvider
        return LocalInpaintProvider(**kwargs)
    raise ValueError(
        f"unknown provider '{name}' "
        "(expected: seedance, seedance-fast, wan-vace, local)"
    )


__all__ = ["CleanRequest", "CleaningProvider", "ProviderError", "get_provider"]
