from marshmallow import Schema, fields, validate, validates, ValidationError, EXCLUDE


class UserRegisterSchema(Schema):
    class Meta:
        unknown = EXCLUDE  # Mencegah Mass Assignment

    username = fields.Str(
        required=True,
        validate=[
            validate.Length(min=4, max=30, error="Username harus antara 4 hingga 30 karakter."),
            validate.Regexp(r'^[a-zA-Z0-9_]+$', error="Username hanya boleh berisi huruf, angka, dan underscore.")
        ],
        error_messages={"required": "Field username wajib diisi."}
    )
    email = fields.Email(
        required=True,
        error_messages={
            "required": "Field email wajib diisi.",
            "invalid": "Format alamat email tidak valid."
        }
    )
    password = fields.Str(
        required=True,
        load_only=True,
        validate=validate.Length(min=8, error="Password minimal harus 8 karakter."),
        error_messages={"required": "Field password wajib diisi."}
    )
    age = fields.Int(
        required=False,
        validate=validate.Range(min=17, max=100, error="Usia harus berada di rentang 17 hingga 100 tahun.")
    )
    role = fields.Str(
        load_default="Petani",
        validate=validate.OneOf(["Petani", "user", "admin"], error="Role tidak valid.")
    )

    @validates("username")
    def validate_reserved_username(self, value, **kwargs):
        reserved = {"admin", "root", "superuser", "system"}
        if value.lower() in reserved:
            raise ValidationError(f"Username '{value}' dilindungi sistem dan tidak dapat digunakan.")


class UserUpdateSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    username = fields.Str(
        validate=[
            validate.Length(min=4, max=30, error="Username harus antara 4 hingga 30 karakter."),
            validate.Regexp(r'^[a-zA-Z0-9_]+$', error="Username hanya boleh berisi huruf, angka, dan underscore.")
        ]
    )
    email = fields.Email(error_messages={"invalid": "Format alamat email tidak valid."})
    password = fields.Str(
        load_only=True,
        validate=validate.Length(min=8, error="Password minimal harus 8 karakter.")
    )