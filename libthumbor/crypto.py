# libthumbor - python extension to thumbor
# https://github.com/thumbor/libthumbor

# Licensed under the MIT license:
# http://www.opensource.org/licenses/mit-license
# Copyright (c) 2011 Bernardo Heynemann heynemann@gmail.com

"""Encrypted URLs for thumbor encryption."""

import warnings
from collections.abc import Mapping
from typing import Any, Unpack

from libthumbor.url import (
    KNOWN_OPTIONS,
    UrlOptions,
    plain_image_url,
    read_flag,
    unsafe_url,
)
from libthumbor.url_signers.base64_hmac_sha1 import UrlSigner


class CryptoURL:
    """Class responsible for generating encrypted URLs for thumbor"""

    def __init__(self, key: str | bytes | bytearray) -> None:
        """
        Initializes the encryptor with the proper key
        :param key: secret key to use for hashing.
        """

        self.signer = UrlSigner(key)
        self.key = self.signer.security_key

    def generate_new(self, options: Mapping[str, Any]) -> str:
        url = plain_image_url(**options)
        signature = self.signer.signature(url).decode("ascii")

        return f"/{signature}/{url}"

    def generate(self, **options: Unpack[UrlOptions]) -> str:
        """Generates an encrypted URL with the specified options"""

        if not KNOWN_OPTIONS.issuperset(options):
            unknown = sorted(options.keys() - KNOWN_OPTIONS)
            warnings.warn(
                f"Ignoring unknown thumbor URL options: {', '.join(unknown)}. "
                "Unknown options will raise an error in libthumbor 4.0.",
                DeprecationWarning,
                stacklevel=2,
            )

        if read_flag(options, "unsafe"):
            return unsafe_url(**options)

        return self.generate_new(options)
