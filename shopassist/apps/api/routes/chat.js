var express = require('express');
var router = express.Router();

/* GET users listing. */
router.get('/', function (req, res, next) {
  res.json({
    "message": "Hello, Good Morning"
  });
});
/* POST users listing. */
router.post('/', function (req, res, next) {
  var message = req.body.message;
  res.json(
    { "reply": message, "model": "qwen2.5-coder:0.5b" }
  );
});

module.exports = router;
