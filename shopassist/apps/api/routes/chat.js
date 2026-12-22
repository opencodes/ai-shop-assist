var express = require('express');
var router = express.Router();

/* GET users listing. */
router.get('/', function (req, res, next) {
  res.json({

  });
});
/* POST users listing. */
router.post('/', function (req, res, next) {
  res.json(
    { message: 'Say hello in five words or fewer.' }
  );
});

module.exports = router;
