# thumbor imaging service
# https://github.com/thumbor/thumbor/wiki

# Licensed under the MIT license:
# http://www.opensource.org/licenses/mit-license
# Copyright (c) 2011 globo.com timehome@corp.globo.com

import base64
import hashlib
import hmac
from unittest import TestCase

from libthumbor.url_signers.base64_hmac_sha1 import UrlSigner


class Base64HmacSha1UrlSignerTestCase(TestCase):
    def test_can_create_signer(self):
        signer = UrlSigner(security_key="something")
        assert isinstance(signer, UrlSigner)
        assert signer.security_key == b"something"

    def test_can_sign_url(self):
        signer = UrlSigner(security_key="something")
        url = "10x11:12x13/-300x-300/center/middle/smart/some/image.jpg"
        expected = base64.urlsafe_b64encode(
            hmac.new("something".encode(), url.encode("utf-8"), hashlib.sha1).digest()
        )
        actual = signer.signature(url)
        assert actual == expected

    def test_validate_accepts_the_signature_as_text_or_bytes(self):
        signer = UrlSigner(security_key="something")
        url = "10x11:12x13/-300x-300/center/middle/smart/some/image.jpg"
        signature = signer.signature(url)

        assert signer.validate(signature, url)
        assert signer.validate(signature.decode("ascii"), url)
        assert signer.validate(bytearray(signature), url)
        assert signer.validate(memoryview(signature), url)

    def test_validate_rejects_a_wrong_signature(self):
        signer = UrlSigner(security_key="something")
        url = "10x11:12x13/-300x-300/center/middle/smart/some/image.jpg"

        assert not signer.validate(b"not-the-signature", url)
        assert not signer.validate("not-the-signature", url)
        assert not signer.validate(memoryview(b"not-the-signature"), url)

    def test_validate_rejects_text_that_cannot_be_encoded(self):
        signer = UrlSigner(security_key="something")
        url = "10x11:12x13/-300x-300/center/middle/smart/some/image.jpg"

        assert not signer.validate("\ud800not-the-signature", url)

    def test_validate_rejects_a_signature_that_is_not_text_or_bytes(self):
        signer = UrlSigner(security_key="something")
        url = "10x11:12x13/-300x-300/center/middle/smart/some/image.jpg"

        assert not signer.validate(None, url)
        assert not signer.validate(0, url)
